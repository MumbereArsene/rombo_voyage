from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views import View

from apps.bookings.models import Booking
from apps.bookings.services import cancel_booking
from apps.core.mixins import TravelerRequiredMixin


class TravelerCancelBookingView(TravelerRequiredMixin, View):
    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, traveler=request.user)
        if booking.status not in (Booking.Status.PENDING, Booking.Status.PAID, Booking.Status.CONFIRMED):
            messages.error(request, "Cette réservation ne peut plus être annulée.")
            return redirect("traveler:booking_detail", pk=pk)
        refund = booking.status == Booking.Status.PAID
        cancel_booking(
            booking=booking,
            reason=request.POST.get("reason", "Annulation voyageur"),
            actor=request.user,
            refund=refund,
        )
        messages.success(
            request,
            "Réservation annulée." + (" Remboursement enregistré (écritures correctives)." if refund else ""),
        )
        return redirect("traveler:cancellations")
