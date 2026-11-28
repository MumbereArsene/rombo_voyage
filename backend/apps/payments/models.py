import uuid

from django.db import models

from apps.core.models import AgencyScopedModel


class Payment(AgencyScopedModel):
    class Method(models.TextChoices):
        MOBILE_MONEY = "mobile_money", "Mobile Money"
        AIRTEL = "airtel_money", "Airtel Money"
        MPESA = "mpesa", "M-Pesa"
        ORANGE = "orange_money", "Orange Money"
        CASH = "cash", "Espèces guichet"
        CARD = "card", "Carte"

    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        SUCCESS = "success", "Réussi"
        FAILED = "failed", "Échoué"
        REFUNDED = "refunded", "Remboursé"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    booking = models.ForeignKey("bookings.Booking", on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=32, choices=Method.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    provider_reference = models.CharField(max_length=128, blank=True, db_index=True)
    provider_payload = models.JSONField(default=dict, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.method} {self.amount} ({self.status})"