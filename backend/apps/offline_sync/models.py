import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import AgencyScopedModel, TimeStampedModel


class BoardingDevice(AgencyScopedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        ACTIVE = "active", "Actif"
        REVOKED = "revoked", "Révoqué"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    device_uid = models.CharField(max_length=128, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    last_seen_at = models.DateTimeField(null=True, blank=True)
    assigned_trip = models.ForeignKey(
        "trips.Trip",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="boarding_devices",
    )

    def __str__(self):
        return f"{self.name} ({self.device_uid})"


class OfflineSyncBatch(AgencyScopedModel):
    class Status(models.TextChoices):
        RECEIVED = "received", "Reçu"
        PROCESSED = "processed", "Traité"
        CONFLICT = "conflict", "Conflit"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(BoardingDevice, on_delete=models.CASCADE, related_name="sync_batches")
    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE, related_name="sync_batches")
    payload = models.JSONField(default=list)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED)
    conflicts = models.JSONField(default=list, blank=True)
    received_at = models.DateTimeField(default=timezone.now)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-received_at"]


class OfflineBoardingEvent(TimeStampedModel):
    """Idempotent offline boarding event before/after sync."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client_event_id = models.UUIDField(unique=True)
    agency = models.ForeignKey("agencies.Agency", on_delete=models.CASCADE)
    device = models.ForeignKey(BoardingDevice, on_delete=models.CASCADE, related_name="events")
    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE)
    ticket = models.ForeignKey(
        "tickets.Ticket", on_delete=models.SET_NULL, null=True, blank=True
    )
    ticket_token = models.CharField(max_length=128)
    controller = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    result = models.CharField(max_length=32)
    is_provisional = models.BooleanField(default=True)
    local_checked_at = models.DateTimeField()
    server_received_at = models.DateTimeField(null=True, blank=True)
    sync_batch = models.ForeignKey(
        OfflineSyncBatch, on_delete=models.SET_NULL, null=True, blank=True, related_name="events"
    )

    class Meta:
        ordering = ["-local_checked_at"]