from django.urls import path

from apps.accounts import views
from apps.accounts.views_traveler_extra import (
    TravelerBookingDetailView,
    TravelerCancellationsView,
    TravelerFavoritesView,
    TravelerNotificationsView,
    TravelerPaymentsView,
    TravelerRefundsView,
    TravelerSecurityView,
    TravelerSupportView,
)
from apps.bookings.views_traveler import TravelerBookingListView
from apps.bookings.views_traveler_actions import TravelerCancelBookingView
from apps.reviews.views import TravelerReviewsView
from apps.tickets.views_traveler import TravelerTicketListView

app_name = "traveler"

urlpatterns = [
    path("", views.TravelerDashboardView.as_view(), name="dashboard"),
    path("profile/", views.TravelerProfileView.as_view(), name="profile"),
    path("tickets/", TravelerTicketListView.as_view(), name="tickets"),
    path("bookings/", TravelerBookingListView.as_view(), name="bookings"),
    path("bookings/<uuid:pk>/", TravelerBookingDetailView.as_view(), name="booking_detail"),
    path("bookings/<uuid:pk>/cancel/", TravelerCancelBookingView.as_view(), name="booking_cancel"),
    path("payments/", TravelerPaymentsView.as_view(), name="payments"),
    path("notifications/", TravelerNotificationsView.as_view(), name="notifications"),
    path("cancellations/", TravelerCancellationsView.as_view(), name="cancellations"),
    path("refunds/", TravelerRefundsView.as_view(), name="refunds"),
    path("reviews/", TravelerReviewsView.as_view(), name="reviews"),
    path("favorites/", TravelerFavoritesView.as_view(), name="favorites"),
    path("support/", TravelerSupportView.as_view(), name="support"),
    path("security/", TravelerSecurityView.as_view(), name="security"),
    path("explore/", views.TravelerDashboardView.as_view(), name="explore"),
]