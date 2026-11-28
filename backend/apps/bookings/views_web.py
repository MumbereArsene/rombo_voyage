from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView

from apps.bookings.services import create_booking
from apps.trips.models import Trip


class BookingCreateView(LoginRequiredMixin, View):
    def post(self, request, trip_id):
        trip = get_object_or_404(Trip, pk=trip_id)
        seats = request.POST.getlist("seats") or request.POST.get("seats", "").split(",")
        seats = [s.strip() for s in seats if s.strip()]
        try:
            booking = create_booking(
                trip=trip,
                user=request.user,
                seat_numbers=seats,
                passenger_name=request.POST.get("passenger_name") or request.user.get_full_name(),
                passenger_phone=request.POST.get("passenger_phone", ""),
                passenger_email=request.POST.get("passenger_email", request.user.email),
            )
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("public:trip_detail", pk=trip_id)
        messages.success(request, f"Réservation {booking.reference} créée.")
        return redirect("bookings:checkout", pk=booking.pk)


class BookingCheckoutView(LoginRequiredMixin, TemplateView):
    template_name = "public/checkout.html"

    def get_context_data(self, **kwargs):
        from apps.bookings.models import Booking

        ctx = super().get_context_data(**kwargs)
        ctx["booking"] = get_object_or_404(
            Booking.objects.select_related("trip", "trip__route", "trip__agency").prefetch_related("booking_seats__seat"),
            pk=self.kwargs["pk"],
            traveler=self.request.user,
        )
        return ctx