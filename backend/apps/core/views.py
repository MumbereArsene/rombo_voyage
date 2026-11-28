from django.db.models import Avg, Count, Min
from django.http import JsonResponse
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView

from apps.agencies.models import Agency
from apps.destinations.models import Destination
from apps.reviews.models import Review
from apps.routes.models import Route
from apps.trips.models import Trip


class HealthzView(View):
    """Healthcheck Railway / Docker / reverse-proxy."""

    def get(self, request):
        return JsonResponse({"status": "ok", "service": "rombo-voyage"})


class DestinationContextMixin:
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["destinations"] = Destination.objects.filter(is_active=True).order_by("name")
        ctx["filters"] = getattr(self.request, "GET", {})
        return ctx


class HomeView(TemplateView):
    template_name = "public/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = timezone.localdate()
        destinations = Destination.objects.filter(is_active=True).order_by("name")
        agencies = Agency.objects.filter(
            is_active=True,
            validation_status=Agency.ValidationStatus.APPROVED,
        ).annotate(
            avg_rating=Avg("reviews__rating"),
            review_count=Count("reviews", distinct=True),
        ).order_by("name")[:8]

        routes = (
            Route.objects.filter(is_active=True)
            .select_related("origin", "destination", "agency")
            .annotate(from_price=Min("trips__price"))
            .order_by("origin__name")[:8]
        )
        upcoming = (
            Trip.objects.filter(
                status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED],
                departure_date__gte=today,
            )
            .select_related("agency", "route", "route__origin", "route__destination", "bus")
            .order_by("departure_date", "departure_time")[:6]
        )
        reviews = (
            Review.objects.filter(status=Review.Status.PUBLISHED)
            .select_related("agency", "traveler")
            .order_by("-created_at")[:6]
        )
        open_trips_qs = Trip.objects.filter(
            status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED],
            departure_date__gte=today,
        )
        review_agg = Review.objects.filter(status=Review.Status.PUBLISHED).aggregate(
            average=Avg("rating"),
            count=Count("id"),
        )
        from_price = open_trips_qs.aggregate(m=Min("price"))["m"]
        ctx.update(
            {
                "destinations": destinations,
                "filters": {},
                "featured_agencies": agencies,
                "featured_routes": routes,
                "upcoming_trips": upcoming,
                "published_reviews": reviews,
                "from_price": from_price,
                "review_stats": {
                    "average": round(review_agg["average"], 1) if review_agg["average"] else None,
                    "count": review_agg["count"] or 0,
                },
                "stats": {
                    "agencies": Agency.objects.filter(
                        validation_status=Agency.ValidationStatus.APPROVED, is_active=True
                    ).count(),
                    "destinations": destinations.count(),
                    "routes": Route.objects.filter(is_active=True).count(),
                    "open_trips": open_trips_qs.count(),
                },
            }
        )
        return ctx


class SearchView(DestinationContextMixin, TemplateView):
    template_name = "public/search.html"

    def get_context_data(self, **kwargs):
        from apps.trips.search import filter_trips, has_search_intent

        ctx = super().get_context_data(**kwargs)
        params = self.request.GET
        ctx["filters"] = params
        ctx["show_results"] = has_search_intent(params)
        ctx["agencies"] = Agency.objects.filter(
            is_active=True,
            validation_status=Agency.ValidationStatus.APPROVED,
        ).order_by("name")
        if ctx["show_results"]:
            trips = filter_trips(params)
            ctx["trips"] = trips[:50]
            ctx["result_count"] = trips.count()
        else:
            ctx["trips"] = []
            ctx["result_count"] = 0
        return ctx


class AgenciesListView(TemplateView):
    template_name = "public/agencies.html"


class ContactView(TemplateView):
    template_name = "public/contact.html"


class TicketVerifyView(TemplateView):
    template_name = "public/ticket_verify.html"