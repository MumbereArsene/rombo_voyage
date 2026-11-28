from django.conf import settings
from django.db import models

from apps.core.models import AgencyScopedModel


class BoardingRecord(AgencyScopedModel):
    class Result(models.TextChoices):
        VALID = "valid", "Billet valide"
        ALREADY_USED = "already_used", "Billet déjà utilisé"
        CANCELLED = "cancelled", "Billet annulé"
        EXPIRED = "expired", "Billet expiré"
        NOT_FOUND = "not_found", "Billet inexistant"
        WRONG_TRIP = "wrong_trip", "Autre voyage"

    ticket = models.ForeignKey(
        "tickets.Ticket",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="boarding_records",
    )
    trip = models.ForeignKey(
        "trips.Trip", on_delete=models.SET_NULL, null=True, blank=True, related_name="boarding_records"
    )
    controller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="boarding_checks",
    )
    result = models.CharField(max_length=20, choices=Result.choices)
    raw_code = models.CharField(max_length=255, blank=True)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.result} @ {self.created_at}"