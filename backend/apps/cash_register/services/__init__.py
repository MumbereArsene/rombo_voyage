from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.cash_register.models import CashMovement, CashRegister


@transaction.atomic
def open_cash_register(*, agency, user, name="Caisse principale", opening_balance=Decimal("0")):
    if CashRegister.objects.filter(agency=agency, status=CashRegister.Status.OPEN).exists():
        raise ValueError("Une caisse est déjà ouverte.")
    register = CashRegister.objects.create(
        agency=agency,
        name=name,
        status=CashRegister.Status.OPEN,
        opened_by=user,
        opened_at=timezone.now(),
        opening_balance=opening_balance,
    )
    CashMovement.objects.create(
        agency=agency,
        cash_register=register,
        kind=CashMovement.Kind.OPENING,
        amount=opening_balance,
        created_by=user,
        notes="Ouverture de caisse",
    )
    return register


@transaction.atomic
def close_cash_register(*, register, user, counted_cash):
    if register.status != CashRegister.Status.OPEN:
        raise ValueError("Cette caisse n'est pas ouverte.")
    cash_sales = register.movements.filter(kind=CashMovement.Kind.SALE_CASH).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0")
    refunds = register.movements.filter(kind=CashMovement.Kind.REFUND).aggregate(total=Sum("amount"))[
        "total"
    ] or Decimal("0")
    expected = register.opening_balance + cash_sales - refunds
    register.status = CashRegister.Status.CLOSED
    register.closed_by = user
    register.closed_at = timezone.now()
    register.expected_cash = expected
    register.closing_balance = counted_cash
    register.variance = counted_cash - expected
    register.save()
    CashMovement.objects.create(
        agency=register.agency,
        cash_register=register,
        kind=CashMovement.Kind.CLOSING,
        amount=counted_cash,
        created_by=user,
        notes=f"Écart: {register.variance}",
    )
    return register