from django.conf import settings
from django.db import models

from apps.core.models import AgencyScopedModel


class CashRegister(AgencyScopedModel):
    class Status(models.TextChoices):
        OPEN = "open", "Ouverte"
        CLOSED = "closed", "Clôturée"

    name = models.CharField(max_length=100, default="Caisse principale")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.CLOSED)
    opened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cash_registers_opened",
    )
    closed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cash_registers_closed",
    )
    opened_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    opening_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    closing_balance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    expected_cash = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    variance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class CashMovement(AgencyScopedModel):
    class Kind(models.TextChoices):
        SALE_CASH = "sale_cash", "Vente espèces"
        SALE_ELECTRONIC = "sale_electronic", "Vente électronique"
        REFUND = "refund", "Remboursement"
        EXPENSE = "expense", "Dépense"
        ADJUSTMENT = "adjustment", "Ajustement"
        OPENING = "opening", "Ouverture"
        CLOSING = "closing", "Clôture"

    cash_register = models.ForeignKey(
        CashRegister, on_delete=models.CASCADE, related_name="movements"
    )
    kind = models.CharField(max_length=32, choices=Kind.choices)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reference = models.CharField(max_length=64, blank=True)
    sale = models.ForeignKey(
        "sales.Sale", on_delete=models.SET_NULL, null=True, blank=True, related_name="cash_movements"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="cash_movements",
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.kind}: {self.amount}"