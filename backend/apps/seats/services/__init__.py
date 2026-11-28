from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.seats.models import Seat


def generate_seats_for_trip(trip):
    """Create seat rows from bus capacity / layout."""
    bus = trip.bus
    if not bus:
        return []
    layout = bus.seat_layout or {}
    rows = int(layout.get("rows") or max(1, (bus.capacity + 3) // 4))
    cols = int(layout.get("cols") or 4)
    seats = []
    n = 1
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            if n > bus.capacity:
                break
            seats.append(
                Seat(trip=trip, bus=bus, number=str(n), row=r, column=c, status=Seat.Status.AVAILABLE)
            )
            n += 1
        if n > bus.capacity:
            break
    return Seat.objects.bulk_create(seats)


@transaction.atomic
def lock_seats(trip, seat_numbers, user):
    ttl = getattr(settings, "SEAT_LOCK_TTL_SECONDS", 300)
    until = timezone.now() + timedelta(seconds=ttl)
    seats = list(
        Seat.objects.select_for_update()
        .filter(trip=trip, number__in=seat_numbers)
        .order_by("number")
    )
    if len(seats) != len(set(seat_numbers)):
        raise ValueError("Un ou plusieurs sièges sont introuvables.")
    for seat in seats:
        seat.release_lock_if_expired()
        if seat.status not in (Seat.Status.AVAILABLE,):
            if not (
                seat.status == Seat.Status.LOCKED
                and seat.locked_by_id == getattr(user, "id", None)
                and not seat.is_lock_expired
            ):
                raise ValueError(f"Le siège {seat.number} n'est plus disponible.")
        seat.status = Seat.Status.LOCKED
        seat.locked_until = until
        seat.locked_by = user
        seat.save(update_fields=["status", "locked_until", "locked_by", "updated_at"])
    return seats


@transaction.atomic
def release_expired_locks():
    now = timezone.now()
    return Seat.objects.filter(status=Seat.Status.LOCKED, locked_until__lte=now).update(
        status=Seat.Status.AVAILABLE,
        locked_until=None,
        locked_by=None,
    )