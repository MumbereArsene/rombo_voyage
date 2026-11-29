import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class CommissionRule(TimeStampedModel):
    class Scope(models.TextChoices):
        GLOBAL = "global", "Globale"
        AGENCY = "agency", "Par agence"

    class Mode(models.TextChoices):
        FIXED = "fixed", "Fixe par billet"
        PERCENT = "percent", "Pourcentage"

    class Channel(models.TextChoices):
        ANY = "", "Tous canaux"
        ONLINE = "online", "En ligne"
        COUNTER = "counter", "Guichet"
        PARTNER = "partner", "Partenaire"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    scope = models.CharField(max_length=16, choices=Scope.choices, default=Scope.GLOBAL)
    agency = models.ForeignKey(
        "agencies.Agency",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="commission_rules",
    )
    channel = models.CharField(max_length=20, blank=True, default="")
    mode = models.CharField(max_length=16, choices=Mode.choices, default=Mode.FIXED)
    fixed_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    percent = models.DecimalField(max_digits=6, decimal_places=3, default=Decimal("0"))
    is_active = models.BooleanField(default=True)
    priority = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["priority", "-created_at"]

    def __str__(self):
        return self.name

    def compute(self, *, gross_amount: Decimal, ticket_count: int) -> Decimal:
        if self.mode == self.Mode.FIXED:
            return (self.fixed_amount * ticket_count).quantize(Decimal("0.01"))
        return (gross_amount * self.percent / Decimal("100")).quantize(Decimal("0.01"))


class CommissionEntry(TimeStampedModel):
    class Status(models.TextChoices):
        DUE = "due", "Due"
        SETTLED = "settled", "Réglée"
        REVERSED = "reversed", "Contrepassée"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agency = models.ForeignKey("agencies.Agency", on_delete=models.PROTECT, related_name="commission_entries")
    booking = models.ForeignKey("bookings.Booking", on_delete=models.PROTECT, related_name="commission_entries")
    sale = models.ForeignKey(
        "sales.Sale",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="commission_entries",
    )
    payment = models.ForeignKey(
        "payments.Payment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="commission_entries",
    )
    rule = models.ForeignKey(
        CommissionRule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="entries",
    )
    channel = models.CharField(max_length=20)
    ticket_count = models.PositiveIntegerField(default=1)
    gross_amount = models.DecimalField(max_digits=12, decimal_places=2)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2)
    agency_net_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DUE)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["agency", "status"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self):
        return f"{self.agency} {self.commission_amount} ({self.status})"

    def delete(self, *args, **kwargs):
        raise PermissionError("Une écriture de commission ne peut pas être supprimée.")


class CommissionSettlement(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        RECORDED = "recorded", "Enregistré"
        CANCELLED = "cancelled", "Annulé"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agency = models.ForeignKey("agencies.Agency", on_delete=models.PROTECT, related_name="commission_settlements")
    reference = models.CharField(max_length=64, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    period_start = models.DateField(null=True, blank=True)
    period_end = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RECORDED)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="commission_settlements",
    )
    entries = models.ManyToManyField(CommissionEntry, blank=True, related_name="settlements")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.reference
