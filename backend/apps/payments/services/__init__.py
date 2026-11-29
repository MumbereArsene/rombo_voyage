import hashlib
import hmac

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.audit.services import log_action
from apps.bookings.services import confirm_booking_paid
from apps.payments.models import Payment


def payment_stub_enabled():
    if getattr(settings, "PAYMENT_STUB", None) is not None:
        return bool(settings.PAYMENT_STUB)
    return bool(settings.DEBUG)


def verify_webhook_signature(*, body: bytes, signature: str) -> bool:
    secret = getattr(settings, "PAYMENT_WEBHOOK_SECRET", "") or ""
    if not secret:
        # No secret configured: only allow in stub/debug mode
        return payment_stub_enabled()
    if not signature:
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    provided = signature.replace("sha256=", "").strip()
    return hmac.compare_digest(expected, provided)


@transaction.atomic
def initiate_payment(*, booking, method, amount=None):
    if booking.status == booking.Status.PAID:
        raise ValueError("Cette réservation est déjà payée.")
    if booking.status in (booking.Status.CANCELLED, booking.Status.EXPIRED, booking.Status.REFUNDED):
        raise ValueError("Réservation non payable.")
    payment = Payment.objects.create(
        agency=booking.agency,
        booking=booking,
        amount=amount or booking.total_price,
        method=method,
        status=Payment.Status.PENDING,
    )
    return payment


@transaction.atomic
def confirm_payment_from_provider(
    *,
    payment_id=None,
    provider_reference="",
    payload=None,
    allow_stub=False,
    expected_amount=None,
):
    """Server-side confirmation only — never trust browser alone."""
    payload = payload or {}
    if not payment_id and not provider_reference:
        raise Payment.DoesNotExist("payment_id or provider_reference required")

    if payment_id:
        payment = Payment.objects.select_for_update().select_related("booking").get(pk=payment_id)
    else:
        payment = (
            Payment.objects.select_for_update()
            .select_related("booking")
            .get(provider_reference=provider_reference)
        )

    if payment.status == Payment.Status.SUCCESS:
        return payment

    # Amount check when provider sends one
    check_amount = expected_amount if expected_amount is not None else payload.get("amount")
    if check_amount is not None:
        from decimal import Decimal

        if Decimal(str(check_amount)) != payment.amount:
            payment.status = Payment.Status.FAILED
            payment.provider_payload = {**payload, "error": "amount_mismatch"}
            payment.save(update_fields=["status", "provider_payload", "updated_at"])
            raise ValueError("Montant paiement incorrect.")

    provider_status = str(payload.get("status", "success")).lower()
    if provider_status in ("failed", "error", "cancelled"):
        payment.status = Payment.Status.FAILED
        payment.provider_payload = payload
        payment.save(update_fields=["status", "provider_payload", "updated_at"])
        return payment

    if payload.get("source") == "dev_stub" and not (allow_stub or payment_stub_enabled()):
        raise PermissionError("PAYMENT_STUB désactivé : confirmation stub refusée.")

    payment.status = Payment.Status.SUCCESS
    payment.provider_payload = payload
    payment.provider_reference = provider_reference or payment.provider_reference or str(payment.id)
    payment.paid_at = timezone.now()
    payment.save()

    tickets = confirm_booking_paid(payment.booking)
    from apps.sales.models import Sale
    from apps.sales.services import create_sale_record

    channel = (
        Sale.Channel.COUNTER
        if payment.booking.channel == payment.booking.Channel.COUNTER
        else Sale.Channel.ONLINE
    )
    create_sale_record(booking=payment.booking, payment=payment, channel=channel)

    log_action(
        user=None,
        action="payment.confirmed",
        object_type="Payment",
        object_id=str(payment.id),
        agency=payment.agency,
        metadata={"booking": payment.booking.reference, "tickets": len(tickets)},
    )
    return payment


@transaction.atomic
def confirm_cash_payment(*, booking, agent):
    payment = initiate_payment(booking=booking, method=Payment.Method.CASH)
    payment.provider_reference = f"CASH-{booking.reference}"
    payment.save(update_fields=["provider_reference"])
    return confirm_payment_from_provider(
        payment_id=payment.id,
        provider_reference=payment.provider_reference,
        payload={"agent_id": agent.id, "channel": "counter"},
        allow_stub=True,
    )
