from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.api.views import LoginAPIView, MeAPIView, RegisterAPIView
from apps.agencies.api.views import AgencyListAPIView, MyAgencyAPIView, SuperAdminAgencyListAPIView
from apps.boarding.api.views import BoardingCheckAPIView
from apps.bookings.api.views import AgencyBookingsAPIView, CreateBookingAPIView, MyBookingsAPIView
from apps.destinations.api.views import DestinationListAPIView
from apps.drivers.api.views import DriverListCreateAPIView
from apps.fleet.api.views import BusListCreateAPIView
from apps.payments.api.views import InitiatePaymentAPIView, PaymentWebhookAPIView
from apps.routes.api.views import RouteListCreateAPIView
from apps.seats.api.views import LockSeatsAPIView, TripSeatsAPIView
from apps.offline_sync.api.views import OfflineSyncAPIView, TripOfflineManifestAPIView
from apps.tickets.api.views import MyTicketsAPIView, TicketVerifyAPIView
from apps.trips.api.views import AgencyTripListCreateAPIView, TripDetailAPIView, TripSearchAPIView

urlpatterns = [
    # Auth
    path("auth/register/", RegisterAPIView.as_view(), name="api_register"),
    path("auth/login/", LoginAPIView.as_view(), name="api_login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="api_refresh"),
    path("auth/me/", MeAPIView.as_view(), name="api_me"),
    # Public
    path("public/destinations/", DestinationListAPIView.as_view()),
    path("public/agencies/", AgencyListAPIView.as_view()),
    path("public/trips/search/", TripSearchAPIView.as_view()),
    path("public/trips/<uuid:pk>/", TripDetailAPIView.as_view()),
    path("public/trips/<uuid:trip_id>/seats/", TripSeatsAPIView.as_view()),
    path("public/tickets/verify/", TicketVerifyAPIView.as_view()),
    # Traveler
    path("traveler/bookings/", MyBookingsAPIView.as_view()),
    path("traveler/bookings/create/", CreateBookingAPIView.as_view()),
    path("traveler/tickets/", MyTicketsAPIView.as_view()),
    path("traveler/payments/initiate/", InitiatePaymentAPIView.as_view()),
    path("traveler/seats/<uuid:trip_id>/lock/", LockSeatsAPIView.as_view()),
    # Agency
    path("agency/me/", MyAgencyAPIView.as_view()),
    path("agency/routes/", RouteListCreateAPIView.as_view()),
    path("agency/fleet/", BusListCreateAPIView.as_view()),
    path("agency/drivers/", DriverListCreateAPIView.as_view()),
    path("agency/trips/", AgencyTripListCreateAPIView.as_view()),
    path("agency/bookings/", AgencyBookingsAPIView.as_view()),
    path("agency/boarding/check/", BoardingCheckAPIView.as_view()),
    path("boarding/offline/<uuid:trip_id>/manifest/", TripOfflineManifestAPIView.as_view()),
    path("offline-sync/", OfflineSyncAPIView.as_view()),
    # Superadmin
    path("superadmin/agencies/", SuperAdminAgencyListAPIView.as_view()),
    # Webhooks
    path("payments/webhook/", PaymentWebhookAPIView.as_view()),
]