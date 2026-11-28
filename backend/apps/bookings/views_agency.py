from django.views.generic import ListView

from apps.bookings.models import Booking
from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin


class AgencyBookingListView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = Booking
    template_name = "agency/bookings.html"
    context_object_name = "bookings"