from django.urls import path

from apps.bookings.views_web import BookingCheckoutView, BookingCreateView

app_name = "bookings"

urlpatterns = [
    path("trip/<uuid:trip_id>/create/", BookingCreateView.as_view(), name="create"),
    path("<uuid:pk>/checkout/", BookingCheckoutView.as_view(), name="checkout"),
]