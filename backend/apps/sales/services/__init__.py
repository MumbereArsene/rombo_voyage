import secrets
import string

from django.db import transaction

from apps.bookings.models import Booking
from apps.bookings.services import confirm_booking_paid, create_booking
from apps.cash_register.models import CashMovement, CashRegister
from apps.payments.models import Payment
from apps.payments.services import confirm_payment_from_provider, initiate_payment
from apps.sales.models import Sale


def _ref(prefix="SL"):
    alphabet = string.ascii_uppercase + string.digits
    return f"{prefix}-" + "".join(secrets.choice(alphabet) for _ in range(8))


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
    if payment_method == Payment.Method.CASH:
        payment.provider_reference = f"CASH-{booking.reference}"
        payment.save(update_fields=["provider_reference"])
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=payment.provider_reference,
            payload={"agent_id": agent.id, "channel": "counter"},
        )
    else:
        # Electronic: mark pending until webhook; for demo stub confirm
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=f"CTR-{payment.id}",
            payload={"agent_id": agent.id, "channel": "counter", "method": payment_method},
        )

    register = cash_register
    if register is None:
        register = (
            CashRegister.objects.filter(agency=agency, status=CashRegister.Status.OPEN)
            .order_by("-opened_at")
            .first()
        )

    sale = Sale.objects.create(
        agency=agency,
        reference=_ref(),
        booking=booking,
        trip=trip,
        seller=agent,
        channel=Sale.Channel.COUNTER,
        amount=booking.total_price,
        payment_method=payment_method,
        cash_register=register,
        passenger_name=passenger_name,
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