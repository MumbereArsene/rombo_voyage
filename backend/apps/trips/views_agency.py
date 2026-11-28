from django.views.generic import ListView, TemplateView

from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin
from apps.trips.models import Trip


class AgencyTripListView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = Trip
    template_name = "agency/trips.html"
    context_object_name = "trips"


class AgencyTripCalendarView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/trips_calendar.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["trips"] = (
            Trip.objects.for_agency(self.request.agency)
            .select_related("route", "route__origin", "route__destination")
            .order_by("departure_date", "departure_time")[:100]
        )
        return ctx