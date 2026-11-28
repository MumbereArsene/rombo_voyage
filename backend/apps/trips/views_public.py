from django.shortcuts import redirect
from django.views.generic import DetailView, ListView

from apps.reviews.services import agency_rating_stats
from apps.trips.models import Trip


class TripSearchResultsView(ListView):
    """Legacy URL — redirects to /search/ with the same query string."""

    def get(self, request, *args, **kwargs):
        qs = request.GET.urlencode()
        target = "/search/"
        if qs:
            target = f"{target}?{qs}"
        return redirect(target)


class TripDetailView(DetailView):
    model = Trip
    template_name = "public/trip_detail.html"
    context_object_name = "trip"

    def get_queryset(self):
        return Trip.objects.select_related(
            "agency", "route", "route__origin", "route__destination", "bus", "driver"
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["rating"] = agency_rating_stats(self.object.agency)
        ctx["seats"] = self.object.seats.all().order_by("row", "column")
        return ctx
