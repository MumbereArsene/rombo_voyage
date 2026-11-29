from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.payments.services import (
    confirm_payment_from_provider,
    initiate_payment,
    verify_webhook_signature,
)


class InitiatePaymentAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        booking_id = request.data.get("booking_id")
        method = request.data.get("method", Payment.Method.MOBILE_MONEY)
        try:
            booking = Booking.objects.get(pk=booking_id, traveler=request.user)
        except Booking.DoesNotExist:
            return Response({"detail": "Réservation introuvable."}, status=status.HTTP_404_NOT_FOUND)
        try:
            payment = initiate_payment(booking=booking, method=method)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {
                "id": str(payment.id),
                "status": payment.status,
                "amount": str(payment.amount),
                "method": payment.method,
            },
            status=status.HTTP_201_CREATED,
        )


class PaymentWebhookAPIView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        body = request.body or b"{}"
        signature = request.headers.get("X-Rombo-Signature", "")
        if not verify_webhook_signature(body=body, signature=signature):
            return Response({"detail": "invalid_signature"}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            payment = confirm_payment_from_provider(
                payment_id=request.data.get("payment_id"),
                provider_reference=request.data.get("reference", ""),
                payload=request.data,
            )
        except Payment.DoesNotExist:
            return Response({"detail": "not_found"}, status=status.HTTP_404_NOT_FOUND)
        except (ValueError, PermissionError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"ok": True, "status": payment.status})
