from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Seat(TimeStampedModel):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Disponible"
        RESERVED = "reserved", "Réservé"
        OCCUPIED = "occupied", "Occupé"
        BLOCKED = "blocked", "Bloqué"
        LOCKED = "locked", "Verrouillé"

    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE, related_name="seats")
    bus = models.ForeignKey("fleet.Bus", on_delete=models.CASCADE, related_name="seats")
    number = models.CharField(max_length=10)
    row = models.PositiveIntegerField(default=0)
    column = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    locked_until = models.DateTimeField(null=True, blank=True)
    locked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="locked_seats",
    )

    class Meta:
        unique_together = ("trip", "number")
        ordering = ["row", "column", "number"]

    def __str__(self):
        return f"Siège {self.number} ({self.trip_id})"

    @property
    def is_lock_expired(self):
        return self.locked_until is not None and self.locked_until <= timezone.now()

    def release_lock_if_expired(self):
        if self.status == self.Status.LOCKED and self.is_lock_expired:
            self.status = self.Status.AVAILABLE
            self.locked_until = None
            self.locked_by = None
            self.save(update_fields=["status", "locked_until", "locked_by", "updated_at"])