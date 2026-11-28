from django.db import transaction
from django.utils import timezone

from apps.audit.services import log_action
from apps.bookings.services import confirm_booking_paid
from apps.payments.models import Payment


@transaction.atomic
def initiate_payment(*, booking, method, amount=None):
    payment = Payment.objects.create(
        agency=booking.agency,
        booking=booking,
        amount=amount or booking.total_price,
        method=method,
        status=Payment.Status.PENDING,
    )
    return payment


@transaction.atomic
def confirm_payment_from_provider(*, payment_id=None, provider_reference="", payload=None):
    """Server-side confirmation only — never trust browser alone."""
    payload = payload or {}
    if payment_id:
        payment = Payment.objects.select_for_update().get(pk=payment_id)
    else:
        payment = Payment.objects.select_for_update().get(provider_reference=provider_reference)

    if payment.status == Payment.Status.SUCCESS:
        return payment

    payment.status = Payment.Status.SUCCESS
    payment.provider_payload = payload
    payment.provider_reference = provider_reference or payment.provider_reference or str(payment.id)
    payment.paid_at = timezone.now()
    payment.save()

    confirm_booking_paid(payment.booking)
    log_action(
        user=None,
        action="payment.confirmed",
        object_type="Payment",
        object_id=str(payment.id),
        agency=payment.agency,
        metadata={"booking": payment.booking.reference},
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
    )