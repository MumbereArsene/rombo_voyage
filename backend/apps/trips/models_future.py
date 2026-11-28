"""
Stubs architecturaux pour les correspondances multi-segments (CDC v2 §5.6).
Désactivés en V1 — un billet = un voyage = un transporteur.
"""

from django.db import models

from apps.core.models import AgencyScopedModel, TimeStampedModel


class TransportProvider(AgencyScopedModel):
    """Transporteur (propre ou partenaire) — préparation future."""

    name = models.CharField(max_length=200)
    is_own_fleet = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class TripSegment(TimeStampedModel):
    """Segment d'un voyage composé — non utilisé en V1."""

    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE, related_name="segments")
    sequence = models.PositiveIntegerField(default=1)
    provider = models.ForeignKey(
        TransportProvider, on_delete=models.SET_NULL, null=True, blank=True
    )
    origin = models.ForeignKey(
        "destinations.Destination", on_delete=models.PROTECT, related_name="+"
    )
    destination = models.ForeignKey(
        "destinations.Destination", on_delete=models.PROTECT, related_name="+"
    )
    bus = models.ForeignKey("fleet.Bus", on_delete=models.SET_NULL, null=True, blank=True)
    departure_at = models.DateTimeField(null=True, blank=True)
    arrival_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["trip", "sequence"]
        unique_together = ("trip", "sequence")