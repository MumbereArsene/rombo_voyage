import uuid

from django.conf import settings
from django.db import models

from apps.core.models import AgencyScopedModel, TimeStampedModel


class Booking(AgencyScopedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        CONFIRMED = "confirmed", "Confirmée"
        PAID = "paid", "Payée"
        CANCELLED = "cancelled", "Annulée"
        EXPIRED = "expired", "Expirée"
        REFUNDED = "refunded", "Remboursée"
        PARTIAL_REFUND = "partial_refund", "Partiellement remboursée"

    class Channel(models.TextChoices):
        ONLINE = "online", "En ligne"
        COUNTER = "counter", "Guichet"
        PARTNER = "partner", "Partenaire"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference = models.CharField(max_length=32, unique=True, db_index=True)
    trip = models.ForeignKey("trips.Trip", on_delete=models.PROTECT, related_name="bookings")
    traveler = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bookings",
    )
    passenger_name = models.CharField(max_length=200)
    passenger_phone = models.CharField(max_length=32, blank=True)
    passenger_email = models.EmailField(blank=True)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    channel = models.CharField(max_length=20, choices=Channel.choices, default=Channel.ONLINE)
    notes = models.TextField(blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "expires_at"]),
        ]

    def __str__(self):
        return self.reference


class BookingSeat(TimeStampedModel):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="booking_seats")
    seat = models.ForeignKey("seats.Seat", on_delete=models.PROTECT, related_name="booking_seats")
    passenger_name = models.CharField(max_length=200, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ("booking", "seat")

    def __str__(self):
        return f"{self.booking.reference} / {self.seat.number}"