from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.payments.services import initiate_payment, confirm_payment_from_provider


class InitiatePaymentAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        booking_id = request.data.get("booking_id")
        method = request.data.get("method", Payment.Method.MOBILE_MONEY)
        try:
            booking = Booking.objects.get(pk=booking_id, traveler=request.user)
        except Booking.DoesNotExist:
            return Response({"detail": "Réservation introuvable."}, status=status.HTTP_404_NOT_FOUND)
        payment = initiate_payment(booking=booking, method=method)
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
        try:
            payment = confirm_payment_from_provider(
                payment_id=request.data.get("payment_id"),
                provider_reference=request.data.get("reference", ""),
                payload=request.data,
            )
        except Payment.DoesNotExist:
            return Response({"detail": "not_found"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"ok": True, "status": payment.status})