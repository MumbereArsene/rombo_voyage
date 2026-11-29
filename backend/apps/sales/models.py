import uuid

from django.conf import settings
from django.db import models

from apps.core.models import AgencyScopedModel


class Sale(AgencyScopedModel):
    """Counter (guichet) or online sale record — immutable audit trail."""

    class Channel(models.TextChoices):
        COUNTER = "counter", "Guichet"
        ONLINE = "online", "En ligne"

    class Status(models.TextChoices):
        COMPLETED = "completed", "Terminée"
        CANCELLED = "cancelled", "Annulée"
        REFUNDED = "refunded", "Remboursée"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference = models.CharField(max_length=32, unique=True, db_index=True)
    booking = models.OneToOneField(
        "bookings.Booking", on_delete=models.PROTECT, related_name="sale"
    )
    trip = models.ForeignKey("trips.Trip", on_delete=models.PROTECT, related_name="sales")
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="sales",
    )
    channel = models.CharField(max_length=20, choices=Channel.choices, default=Channel.COUNTER)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    agency_net_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=32)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.COMPLETED)
    cash_register = models.ForeignKey(
        "cash_register.CashRegister",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sales",
    )
    passenger_name = models.CharField(max_length=200)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.reference

    def delete(self, *args, **kwargs):
        raise PermissionError("Une vente ne peut pas être supprimée. Annulez-la avec traçabilité.")