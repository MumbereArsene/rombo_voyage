import secrets
import string

from django.db import transaction
from django.db.models import F

from apps.bookings.models import Booking, BookingSeat
from apps.seats.models import Seat
from apps.seats.services import lock_seats
from apps.tickets.services import issue_tickets_for_booking


def generate_reference(prefix="RV"):
    alphabet = string.ascii_uppercase + string.digits
    token = "".join(secrets.choice(alphabet) for _ in range(8))
    return f"{prefix}-{token}"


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
    )
    for seat in seats:
        BookingSeat.objects.create(
            booking=booking,
            seat=seat,
            passenger_name=passenger_name,
            price=trip.price,
        )
        seat.status = Seat.Status.RESERVED
        seat.save(update_fields=["status", "updated_at"])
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
    booking.save(update_fields=["status", "updated_at"])
    for bs in booking.booking_seats.select_related("seat"):
        bs.seat.status = Seat.Status.OCCUPIED
        bs.seat.locked_until = None
        bs.seat.save(update_fields=["status", "locked_until", "updated_at"])
    tickets = issue_tickets_for_booking(booking)
    return tickets