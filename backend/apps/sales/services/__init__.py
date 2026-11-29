import secrets
import string

from django.conf import settings
from django.db import transaction

from apps.bookings.models import Booking
from apps.bookings.services import create_booking
from apps.cash_register.models import CashMovement, CashRegister
from apps.commissions.services import create_commission_for_sale
from apps.payments.models import Payment
from apps.payments.services import confirm_payment_from_provider, initiate_payment
from apps.sales.models import Sale


def _ref(prefix="SL"):
    alphabet = string.ascii_uppercase + string.digits
    return f"{prefix}-" + "".join(secrets.choice(alphabet) for _ in range(8))


@transaction.atomic
def create_sale_record(*, booking, payment, channel, seller=None, cash_register=None):
    """Idempotent sale + commission snapshot for any channel."""
    existing = Sale.objects.filter(booking=booking).first()
    if existing:
        return existing

    sale = Sale.objects.create(
        agency=booking.agency,
        reference=_ref(),
        booking=booking,
        trip=booking.trip,
        seller=seller,
        channel=channel,
        amount=booking.total_price,
        payment_method=payment.method if payment else "",
        cash_register=cash_register,
        passenger_name=booking.passenger_name,
    )
    create_commission_for_sale(sale=sale, payment=payment)
    return sale


@transaction.atomic
def create_counter_sale(
    *,
    agency,
    agent,
    trip,
    seat_numbers,
    passenger_name,
    passenger_phone="",
    payment_method=Payment.Method.CASH,
    cash_register=None,
):
    """Guichet sale using the same seat inventory as online bookings."""
    booking = create_booking(
        trip=trip,
        user=agent,
        seat_numbers=seat_numbers,
        passenger_name=passenger_name,
        passenger_phone=passenger_phone,
    )
    booking.channel = Booking.Channel.COUNTER
    booking.traveler = None
    booking.save(update_fields=["channel", "traveler", "updated_at"])

    payment = initiate_payment(booking=booking, method=payment_method)
    allow_stub = getattr(settings, "PAYMENT_STUB", False)
    if payment_method == Payment.Method.CASH:
        payment.provider_reference = f"CASH-{booking.reference}"
        payment.save(update_fields=["provider_reference"])
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=payment.provider_reference,
            payload={"agent_id": agent.id, "channel": "counter"},
            allow_stub=True,
        )
    elif allow_stub:
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=f"CTR-{payment.id}",
            payload={"agent_id": agent.id, "channel": "counter", "method": payment_method},
            allow_stub=True,
        )
    else:
        raise ValueError(
            "Paiement électronique guichet : en attente de confirmation provider (PAYMENT_STUB désactivé)."
        )

    register = cash_register
    if register is None:
        register = (
            CashRegister.objects.filter(agency=agency, status=CashRegister.Status.OPEN)
            .order_by("-opened_at")
            .first()
        )

    # Sale + commission already created inside confirm_payment_from_provider;
    # ensure counter channel sale exists with seller/register.
    sale = Sale.objects.filter(booking=booking).first()
    if sale:
        sale.seller = agent
        sale.channel = Sale.Channel.COUNTER
        sale.cash_register = register
        sale.save(update_fields=["seller", "channel", "cash_register", "updated_at"])
    else:
        sale = create_sale_record(
            booking=booking,
            payment=payment,
            channel=Sale.Channel.COUNTER,
            seller=agent,
            cash_register=register,
        )

    if register:
        kind = (
            CashMovement.Kind.SALE_CASH
            if payment_method == Payment.Method.CASH
            else CashMovement.Kind.SALE_ELECTRONIC
        )
        CashMovement.objects.create(
            agency=agency,
            cash_register=register,
            kind=kind,
            amount=sale.amount,
            reference=sale.reference,
            sale=sale,
            created_by=agent,
        )
    return sale
