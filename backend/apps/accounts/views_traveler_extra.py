from django.views.generic import DetailView, ListView, TemplateView

from apps.bookings.models import Booking
from apps.core.mixins import TravelerRequiredMixin
from apps.notifications.models import Notification
from apps.payments.models import Payment
from apps.support.models import SupportTicket


class TravelerBookingDetailView(TravelerRequiredMixin, DetailView):
    model = Booking
    template_name = "traveler/booking_detail.html"
    context_object_name = "booking"

    def get_queryset(self):
        return Booking.objects.filter(traveler=self.request.user).select_related(
            "trip", "agency", "trip__route"
        )


class TravelerPaymentsView(TravelerRequiredMixin, ListView):
    model = Payment
    template_name = "traveler/payments.html"
    context_object_name = "payments"

    def get_queryset(self):
        return Payment.objects.filter(booking__traveler=self.request.user).select_related("booking")


class TravelerNotificationsView(TravelerRequiredMixin, ListView):
    model = Notification
    template_name = "traveler/notifications.html"
    context_object_name = "notifications"

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class TravelerCancellationsView(TravelerRequiredMixin, ListView):
    model = Booking
    template_name = "traveler/cancellations.html"
    context_object_name = "bookings"

    def get_queryset(self):
        return Booking.objects.filter(
            traveler=self.request.user, status=Booking.Status.CANCELLED
        )


class TravelerRefundsView(TravelerRequiredMixin, ListView):
    model = Booking
    template_name = "traveler/refunds.html"
    context_object_name = "bookings"

    def get_queryset(self):
        return Booking.objects.filter(
            traveler=self.request.user,
            status__in=[Booking.Status.REFUNDED, Booking.Status.PARTIAL_REFUND],
        )


class TravelerFavoritesView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/favorites.html"


class TravelerSupportView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/support.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["tickets"] = SupportTicket.objects.filter(user=self.request.user)[:20]
        return ctx

    def post(self, request, *args, **kwargs):
        from django.contrib import messages
        from django.shortcuts import redirect

        SupportTicket.objects.create(
            user=request.user,
            subject=request.POST.get("subject", "Assistance")[:200],
            body=request.POST.get("body", ""),
        )
        messages.success(request, "Votre demande a été envoyée.")
        return redirect("traveler:support")


class TravelerSecurityView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/security.html"