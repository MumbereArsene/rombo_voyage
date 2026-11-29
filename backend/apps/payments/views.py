import json

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.payments.services import (
    confirm_cash_payment,
    confirm_payment_from_provider,
    initiate_payment,
    payment_stub_enabled,
    verify_webhook_signature,
)


class StartPaymentView(LoginRequiredMixin, View):
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, pk=booking_id, traveler=request.user)
        method = request.POST.get("method", Payment.Method.MOBILE_MONEY)
        try:
            payment = initiate_payment(booking=booking, method=method)
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("bookings:checkout", pk=booking.id)

        if method == Payment.Method.CASH:
            messages.info(
                request,
                "Paiement au guichet enregistré comme en attente. "
                "Présentez-vous à l’agence : le billet QR sera émis après encaissement.",
            )
            return redirect("traveler:bookings")

        if payment_stub_enabled():
            confirm_payment_from_provider(
                payment_id=payment.id,
                provider_reference=f"STUB-{payment.id}",
                payload={"source": "dev_stub"},
                allow_stub=True,
            )
            messages.success(request, "Paiement confirmé (mode stub). Billets générés.")
            return redirect("traveler:tickets")

        messages.info(
            request,
            "Paiement initié. Le billet sera émis après confirmation du prestataire Mobile Money.",
        )
        return redirect("traveler:payments")


class CounterCashPaymentView(LoginRequiredMixin, View):
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, pk=booking_id, agency=request.agency)
        confirm_cash_payment(booking=booking, agent=request.user)
        messages.success(request, "Paiement espèces enregistré.")
        return redirect("agency:bookings")


@method_decorator(csrf_exempt, name="dispatch")
class PaymentWebhookView(View):
    """Provider webhook — signed server-side confirmation only."""

    def post(self, request):
        body = request.body or b"{}"
        signature = request.headers.get("X-Rombo-Signature") or request.META.get(
            "HTTP_X_ROMBO_SIGNATURE", ""
        )
        if not verify_webhook_signature(body=body, signature=signature):
            return JsonResponse({"ok": False, "error": "invalid_signature"}, status=401)
        try:
            payload = json.loads(body.decode() or "{}")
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
        except (ValueError, PermissionError) as exc:
            return JsonResponse({"ok": False, "error": str(exc)}, status=400)
