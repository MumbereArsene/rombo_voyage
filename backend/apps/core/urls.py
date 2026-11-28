from django.urls import path

from apps.agencies.views import PublicAgencyListView
from apps.core import views
from apps.core.views_legal import (
    CancellationPolicyView,
    HelpView,
    PrivacyView,
    PublicTicketsLookupView,
    TermsView,
)
from apps.destinations.views_public import (
    DestinationListPartial,
    PublicDestinationDetailView,
    PublicDestinationListView,
)
from apps.routes.views_public import PublicRouteDetailView, PublicRouteListView
from apps.trips.views_public import TripDetailView, TripSearchResultsView

app_name = "public"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("search/", views.SearchView.as_view(), name="search"),
    path("search/results/", TripSearchResultsView.as_view(), name="search_results"),
    path("trips/<uuid:pk>/", TripDetailView.as_view(), name="trip_detail"),
    path("agencies/", PublicAgencyListView.as_view(), name="agencies"),
    path("destinations/", PublicDestinationListView.as_view(), name="destinations"),
    path("destinations/<slug:slug>/", PublicDestinationDetailView.as_view(), name="destination_detail"),
    path("routes/", PublicRouteListView.as_view(), name="routes"),
    path("routes/<slug:slug>/", PublicRouteDetailView.as_view(), name="route_detail"),
    path("contact/", views.ContactView.as_view(), name="contact"),
    path("help/", HelpView.as_view(), name="help"),
    path("verify/", views.TicketVerifyView.as_view(), name="ticket_verify"),
    path("tickets/lookup/", PublicTicketsLookupView.as_view(), name="tickets_lookup"),
    path("legal/terms/", TermsView.as_view(), name="legal_terms"),
    path("legal/privacy/", PrivacyView.as_view(), name="legal_privacy"),
    path("legal/cancellation/", CancellationPolicyView.as_view(), name="legal_cancellation"),
    path("partials/destinations/", DestinationListPartial.as_view(), name="destinations_partial"),
]