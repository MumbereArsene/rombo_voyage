from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
import json

from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.payments.services import confirm_cash_payment, confirm_payment_from_provider, initiate_payment


class StartPaymentView(LoginRequiredMixin, View):
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, pk=booking_id, traveler=request.user)
        method = request.POST.get("method", Payment.Method.MOBILE_MONEY)
        payment = initiate_payment(booking=booking, method=method)
        # Never confirm paid booking before provider/agent verification.
        # Dev stub simulates provider callback for online methods only.
        if method == Payment.Method.CASH:
            messages.info(
                request,
                "Paiement au guichet enregistré comme en attente. "
                "Présentez-vous à l’agence : le billet QR sera émis après encaissement.",
            )
            return redirect("traveler:bookings")
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=f"STUB-{payment.id}",
            payload={"source": "dev_stub"},
        )
        messages.success(request, "Paiement confirmé après vérification. Billets générés.")
        return redirect("traveler:tickets")


class CounterCashPaymentView(LoginRequiredMixin, View):
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, pk=booking_id, agency=request.agency)
        confirm_cash_payment(booking=booking, agent=request.user)
        messages.success(request, "Paiement espèces enregistré.")
        return redirect("agency:bookings")


@method_decorator(csrf_exempt, name="dispatch")
class PaymentWebhookView(View):
    """Provider webhook — server-side confirmation only."""

    def post(self, request):
        try:
            payload = json.loads(request.body.decode() or "{}")
        except json.JSONDecodeError:
            payload = {}
        ref = payload.get("reference") or request.POST.get("reference", "")
        payment_id = payload.get("payment_id")
        try:
            payment = confirm_payment_from_provider(
                payment_id=payment_id,
                provider_reference=ref,
                payload=payload,
            )
            return JsonResponse({"ok": True, "payment": str(payment.id)})
        except Payment.DoesNotExist:
            return JsonResponse({"ok": False, "error": "payment_not_found"}, status=404)