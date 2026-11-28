from django.db.models import Avg, Count
from django.utils import timezone

from apps.bookings.models import Booking
from apps.reviews.models import Review
from apps.tickets.models import Ticket
from apps.trips.models import Trip


def agency_rating_stats(agency):
    qs = Review.objects.filter(agency=agency, status=Review.Status.PUBLISHED)
    agg = qs.aggregate(avg=Avg("rating"), count=Count("id"))
    return {
        "average": round(agg["avg"] or 0, 1),
        "count": agg["count"] or 0,
    }


def eligible_bookings_for_review(user):
    """Voyages terminés avec billet, sans avis déjà publié."""
    today = timezone.localdate()
    return (
        Booking.objects.filter(
            traveler=user,
            status=Booking.Status.PAID,
            trip__status=Trip.Status.COMPLETED,
            trip__departure_date__lte=today,
        )
        .exclude(review__isnull=False)
        .filter(tickets__status__in=[Ticket.Status.USED, Ticket.Status.ISSUED])
        .select_related("trip", "agency", "trip__route")
        .distinct()
    )


def can_review_booking(user, booking):
    if booking.traveler_id != user.id:
        return False
    if hasattr(booking, "review"):
        return False
    if booking.status != Booking.Status.PAID:
        return False
    trip = booking.trip
    if trip.status != Trip.Status.COMPLETED and trip.departure_date > timezone.localdate():
        return False
    return booking.tickets.exists()