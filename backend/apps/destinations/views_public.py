from collections import OrderedDict

from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from django.views import View
from django.views.generic import DetailView, ListView

from apps.destinations.models import Destination
from apps.routes.models import Route
from apps.trips.models import Trip


class DestinationListPartial(View):
    def get(self, request):
        q = request.GET.get("q", "").strip()
        qs = Destination.objects.filter(is_active=True)
        if q:
            qs = qs.filter(name__icontains=q)
        data = [{"id": d.id, "name": str(d)} for d in qs[:20]]
        return JsonResponse({"results": data})


class PublicDestinationListView(ListView):
    model = Destination
    template_name = "public/destinations.html"
    context_object_name = "destinations"

    def get_queryset(self):
        return Destination.objects.filter(is_active=True).order_by("name")


class PublicDestinationDetailView(DetailView):
    model = Destination
    template_name = "public/destination_detail.html"
    context_object_name = "destination"
    slug_field = "slug"

    def get_queryset(self):
        return Destination.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        dest = self.object
        today = timezone.localdate()
        direction = self.request.GET.get("dir") or "to"

        routes = (
            Route.objects.filter(is_active=True)
            .filter(Q(origin=dest) | Q(destination=dest))
            .select_related("origin", "destination", "agency")
            .order_by("origin__name", "destination__name")
        )

        trips_qs = (
            Trip.objects.filter(
                departure_date__gte=today,
                status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED, Trip.Status.FULL],
            )
            .select_related(
                "agency", "route", "route__origin", "route__destination", "bus"
            )
            .order_by("departure_date", "departure_time")
        )
        if direction == "from":
            trips_qs = trips_qs.filter(route__origin=dest)
        else:
            trips_qs = trips_qs.filter(route__destination=dest)
            direction = "to"

        trips_by_date = OrderedDict()
        for t in trips_qs[:60]:
            trips_by_date.setdefault(t.departure_date, []).append(t)

        ctx.update(
            {
                "routes": routes,
                "trips_by_date": trips_by_date,
                "direction": direction,
                "trip_count": trips_qs.count(),
                "search_to_url": f"/search/?destination={dest.id}#resultats",
                "search_from_url": f"/search/?origin={dest.id}#resultats",
            }
        )
        return ctx
