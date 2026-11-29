import secrets
import string
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import Sum

from apps.commissions.models import CommissionEntry, CommissionRule, CommissionSettlement


def _ref(prefix="STL"):
    alphabet = string.ascii_uppercase + string.digits
    return f"{prefix}-" + "".join(secrets.choice(alphabet) for _ in range(8))


def resolve_commission_rule(*, agency, channel: str):
    channel = channel or ""
    qs = CommissionRule.objects.filter(is_active=True)
    agency_rules = qs.filter(scope=CommissionRule.Scope.AGENCY, agency=agency).order_by("priority")
    for rule in agency_rules:
        if rule.channel in ("", channel):
            return rule
    global_rules = qs.filter(scope=CommissionRule.Scope.GLOBAL, agency__isnull=True).order_by("priority")
    for rule in global_rules:
        if rule.channel in ("", channel):
            return rule
    return None


def default_commission(*, gross_amount: Decimal, ticket_count: int) -> Decimal:
    mode = getattr(settings, "DEFAULT_COMMISSION_MODE", "fixed")
    if mode == "percent":
        pct = Decimal(str(getattr(settings, "DEFAULT_COMMISSION_PERCENT", "0")))
        return (gross_amount * pct / Decimal("100")).quantize(Decimal("0.01"))
    fixed = Decimal(str(getattr(settings, "DEFAULT_COMMISSION_FIXED", "1")))
    return (fixed * ticket_count).quantize(Decimal("0.01"))


@transaction.atomic
def create_commission_for_sale(*, sale, payment=None):
    """Immutable snapshot when a sale is confirmed."""
    if CommissionEntry.objects.filter(sale=sale, status=CommissionEntry.Status.DUE).exists():
        return CommissionEntry.objects.filter(sale=sale).first()
    if CommissionEntry.objects.filter(booking=sale.booking, status=CommissionEntry.Status.DUE).exists():
        return CommissionEntry.objects.filter(booking=sale.booking).first()

    booking = sale.booking
    ticket_count = booking.booking_seats.count() or 1
    gross = Decimal(sale.amount)
    channel = sale.channel
    rule = resolve_commission_rule(agency=sale.agency, channel=channel)
    if rule:
        commission = rule.compute(gross_amount=gross, ticket_count=ticket_count)
    else:
        commission = default_commission(gross_amount=gross, ticket_count=ticket_count)
    net = (gross - commission).quantize(Decimal("0.01"))

    entry = CommissionEntry.objects.create(
        agency=sale.agency,
        booking=booking,
        sale=sale,
        payment=payment,
        rule=rule,
        channel=channel,
        ticket_count=ticket_count,
        gross_amount=gross,
        commission_amount=commission,
        agency_net_amount=net,
        status=CommissionEntry.Status.DUE,
    )

    # Snapshot on sale if fields exist
    update_fields = []
    if hasattr(sale, "commission_amount"):
        sale.commission_amount = commission
        update_fields.append("commission_amount")
    if hasattr(sale, "agency_net_amount"):
        sale.agency_net_amount = net
        update_fields.append("agency_net_amount")
    if update_fields:
        sale.save(update_fields=update_fields + ["updated_at"] if hasattr(sale, "updated_at") else update_fields)

    return entry


@transaction.atomic
def reverse_commissions_for_booking(*, booking, reason=""):
    entries = CommissionEntry.objects.select_for_update().filter(
        booking=booking, status=CommissionEntry.Status.DUE
    )
    for entry in entries:
        entry.status = CommissionEntry.Status.REVERSED
        entry.notes = (entry.notes + f"\nReversed: {reason}").strip()
        entry.save(update_fields=["status", "notes", "updated_at"])
    return entries.count()


def agency_commission_balance(agency):
    due = (
        CommissionEntry.objects.filter(agency=agency, status=CommissionEntry.Status.DUE).aggregate(
            t=Sum("commission_amount")
        )["t"]
        or Decimal("0")
    )
    settled = (
        CommissionEntry.objects.filter(agency=agency, status=CommissionEntry.Status.SETTLED).aggregate(
            t=Sum("commission_amount")
        )["t"]
        or Decimal("0")
    )
    return {"due": due, "settled": settled, "balance": due}


@transaction.atomic
def record_settlement(*, agency, amount, recorded_by=None, period_start=None, period_end=None, notes="", entry_ids=None):
    settlement = CommissionSettlement.objects.create(
        agency=agency,
        reference=_ref(),
        amount=amount,
        period_start=period_start,
        period_end=period_end,
        notes=notes,
        recorded_by=recorded_by,
        status=CommissionSettlement.Status.RECORDED,
    )
    qs = CommissionEntry.objects.select_for_update().filter(
        agency=agency, status=CommissionEntry.Status.DUE
    )
    if entry_ids:
        qs = qs.filter(pk__in=entry_ids)
    else:
        qs = qs.order_by("created_at")
    linked = []
    remaining = Decimal(amount)
    for entry in qs:
        if remaining <= 0:
            break
        linked.append(entry)
        entry.status = CommissionEntry.Status.SETTLED
        entry.save(update_fields=["status", "updated_at"])
        remaining -= entry.commission_amount
    settlement.entries.set(linked)
    return settlement
