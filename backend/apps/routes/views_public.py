from django.db.models import Count, Min, Q
from django.http import Http404
from django.utils import timezone
from django.utils.text import slugify
from django.views.generic import DetailView, ListView

from apps.routes.models import Route
from apps.trips.models import Trip


def route_public_slug(route):
    return slugify(f"{route.origin.name}-{route.destination.name}-{route.pk}")


class PublicRouteListView(ListView):
    model = Route
    template_name = "public/routes.html"
    context_object_name = "routes"

    def get_queryset(self):
        today = timezone.localdate()
        return (
            Route.objects.filter(is_active=True)
            .select_related("origin", "destination", "agency")
            .annotate(
                from_price=Min(
                    "trips__price",
                    filter=Q(
                        trips__departure_date__gte=today,
                        trips__status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED],
                    ),
                ),
                open_trips=Count(
                    "trips",
                    filter=Q(
                        trips__departure_date__gte=today,
                        trips__status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED],
                    ),
                    distinct=True,
                ),
            )
            .order_by("origin__name", "destination__name")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        for r in ctx["routes"]:
            r.public_slug = route_public_slug(r)
        return ctx


class PublicRouteDetailView(DetailView):
    model = Route
    template_name = "public/route_detail.html"
    context_object_name = "route"

    def get_queryset(self):
        return Route.objects.filter(is_active=True).select_related(
            "origin", "destination", "agency"
        )

    def get_object(self, queryset=None):
        qs = queryset or self.get_queryset()
        slug = self.kwargs.get("slug")
        for route in qs:
            if route_public_slug(route) == slug:
                return route
        raise Http404("Trajet introuvable")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        route = self.object
        today = timezone.localdate()
        trips = (
            Trip.objects.filter(
                route=route,
                departure_date__gte=today,
                status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED, Trip.Status.FULL],
            )
            .select_related("bus", "agency")
            .order_by("departure_date", "departure_time")[:40]
        )
        ctx["trips"] = trips
        ctx["public_slug"] = route_public_slug(route)
        ctx["search_url"] = (
            f"/search/?origin={route.origin_id}&destination={route.destination_id}#resultats"
        )
        return ctx
