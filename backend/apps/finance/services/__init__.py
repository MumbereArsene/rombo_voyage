from decimal import Decimal

from django.db.models import Sum

from apps.finance.models import Expense
from apps.payments.models import Payment


def agency_revenue_summary(agency):
    paid = Payment.objects.filter(agency=agency, status=Payment.Status.SUCCESS).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0")
    pending = Payment.objects.filter(agency=agency, status=Payment.Status.PENDING).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0")
    refunded = Payment.objects.filter(agency=agency, status=Payment.Status.REFUNDED).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0")
    expenses = Expense.objects.filter(agency=agency).aggregate(total=Sum("amount"))["total"] or Decimal(
        "0"
    )
    return {
        "collected": paid,
        "pending": pending,
        "refunded": refunded,
        "expenses": expenses,
        "net": paid - expenses - refunded,
    }