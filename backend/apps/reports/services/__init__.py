from django.db.models import Count, Sum

from apps.agencies.models import Agency
from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.trips.models import Trip


def platform_stats():
    return {
        "agencies": Agency.objects.count(),
        "agencies_approved": Agency.objects.filter(
            validation_status=Agency.ValidationStatus.APPROVED
        ).count(),
        "trips": Trip.objects.count(),
        "bookings": Booking.objects.count(),
        "revenue": Payment.objects.filter(status=Payment.Status.SUCCESS).aggregate(
            total=Sum("amount")
        )["total"]
        or 0,
    }


def agency_trip_revenue(agency):
    return (
        Payment.objects.filter(agency=agency, status=Payment.Status.SUCCESS)
        .values("booking__trip_id")
        .annotate(total=Sum("amount"), count=Count("id"))
        .order_by("-total")
    )