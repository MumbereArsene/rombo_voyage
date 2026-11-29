import secrets
import string
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.bookings.models import Booking, BookingSeat
from apps.seats.models import Seat
from apps.seats.services import lock_seats
from apps.tickets.services import issue_tickets_for_booking


def generate_reference(prefix="RV"):
    alphabet = string.ascii_uppercase + string.digits
    token = "".join(secrets.choice(alphabet) for _ in range(8))
    return f"{prefix}-{token}"


def booking_ttl_seconds():
    return int(getattr(settings, "BOOKING_PENDING_TTL_SECONDS", None) or settings.SEAT_LOCK_TTL_SECONDS or 300)


@transaction.atomic
def create_booking(*, trip, user, seat_numbers, passenger_name, passenger_phone="", passenger_email=""):
    seats = lock_seats(trip, seat_numbers, user)
    booking = Booking.objects.create(
        agency=trip.agency,
        trip=trip,
        traveler=user if getattr(user, "is_authenticated", False) else None,
        passenger_name=passenger_name,
        passenger_phone=passenger_phone,
        passenger_email=passenger_email,
        total_price=trip.price * len(seats),
        reference=generate_reference(),
        status=Booking.Status.PENDING,
        expires_at=timezone.now() + timedelta(seconds=booking_ttl_seconds()),
    )
    for seat in seats:
        BookingSeat.objects.create(
            booking=booking,
            seat=seat,
            passenger_name=passenger_name,
            price=trip.price,
        )
        seat.status = Seat.Status.RESERVED
        seat.locked_until = None
        seat.locked_by = None
        seat.save(update_fields=["status", "locked_until", "locked_by", "updated_at"])
    Trip = trip.__class__
    updated = Trip.objects.filter(pk=trip.pk, available_seats__gte=len(seats)).update(
        available_seats=F("available_seats") - len(seats)
    )
    if not updated:
        raise ValueError("Places insuffisantes sur ce voyage.")
    return booking


@transaction.atomic
def confirm_booking_paid(booking):
    booking.status = Booking.Status.PAID
    booking.expires_at = None
    booking.save(update_fields=["status", "expires_at", "updated_at"])
    for bs in booking.booking_seats.select_related("seat"):
        bs.seat.status = Seat.Status.OCCUPIED
        bs.seat.locked_until = None
        bs.seat.locked_by = None
        bs.seat.save(update_fields=["status", "locked_until", "locked_by", "updated_at"])
    tickets = issue_tickets_for_booking(booking)
    return tickets


@transaction.atomic
def release_booking_inventory(booking):
    """Restore seats and trip capacity for a cancelled/expired booking."""
    seats = list(
        Seat.objects.select_for_update()
        .filter(booking_seats__booking=booking)
        .order_by("id")
    )
    n = 0
    for seat in seats:
        if seat.status in (Seat.Status.RESERVED, Seat.Status.LOCKED, Seat.Status.OCCUPIED):
            seat.status = Seat.Status.AVAILABLE
            seat.locked_until = None
            seat.locked_by = None
            seat.save(update_fields=["status", "locked_until", "locked_by", "updated_at"])
            n += 1
    if n:
        from apps.trips.models import Trip

        Trip.objects.filter(pk=booking.trip_id).update(available_seats=F("available_seats") + n)
    return n


@transaction.atomic
def expire_booking(booking):
    booking = Booking.objects.select_for_update().get(pk=booking.pk)
    if booking.status != Booking.Status.PENDING:
        return False
    release_booking_inventory(booking)
    booking.status = Booking.Status.EXPIRED
    booking.save(update_fields=["status", "updated_at"])
    return True


@transaction.atomic
def cancel_booking(*, booking, reason="", actor=None, refund=False):
    """Cancel a booking with inventory restore. Refund handled separately if needed."""
    booking = Booking.objects.select_for_update().get(pk=booking.pk)
    if booking.status in (Booking.Status.CANCELLED, Booking.Status.EXPIRED, Booking.Status.REFUNDED):
        return booking
    was_paid = booking.status == Booking.Status.PAID
    release_booking_inventory(booking)
    booking.status = Booking.Status.REFUNDED if (refund and was_paid) else Booking.Status.CANCELLED
    booking.notes = (booking.notes + f"\n[{timezone.now().isoformat()}] {reason}").strip()
    booking.expires_at = None
    booking.save(update_fields=["status", "notes", "expires_at", "updated_at"])

    from apps.tickets.models import Ticket

    Ticket.objects.filter(booking=booking, status=Ticket.Status.ISSUED).update(
        status=Ticket.Status.CANCELLED
    )

    if was_paid:
        from apps.sales.models import Sale

        Sale.objects.filter(booking=booking, status=Sale.Status.COMPLETED).update(
            status=Sale.Status.REFUNDED if refund else Sale.Status.CANCELLED
        )
        from apps.commissions.services import reverse_commissions_for_booking

        reverse_commissions_for_booking(booking=booking, reason=reason or "cancellation")

    from apps.audit.services import log_action

    log_action(
        user=actor,
        action="booking.cancelled",
        object_type="Booking",
        object_id=str(booking.id),
        agency=booking.agency,
        metadata={"reason": reason, "refund": refund, "status": booking.status},
    )
    return booking


def expire_pending_bookings(now=None):
    now = now or timezone.now()
    qs = Booking.objects.filter(status=Booking.Status.PENDING, expires_at__lte=now).order_by("expires_at")
    count = 0
    for booking in qs.iterator():
        if expire_booking(booking):
            count += 1
    return count
