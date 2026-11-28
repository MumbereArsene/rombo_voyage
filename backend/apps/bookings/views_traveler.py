from django.views.generic import ListView

from apps.bookings.models import Booking
from apps.core.mixins import TravelerRequiredMixin


class TravelerBookingListView(TravelerRequiredMixin, ListView):
    model = Booking
    template_name = "traveler/bookings.html"
    context_object_name = "bookings"

    def get_queryset(self):
        return Booking.objects.filter(traveler=self.request.user).select_related(
            "trip", "trip__route", "agency"
        )