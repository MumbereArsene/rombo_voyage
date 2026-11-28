from django.db import models

from apps.core.models import AgencyScopedModel


class Route(AgencyScopedModel):
    origin = models.ForeignKey(
        "destinations.Destination",
        on_delete=models.PROTECT,
        related_name="routes_from",
    )
    destination = models.ForeignKey(
        "destinations.Destination",
        on_delete=models.PROTECT,
        related_name="routes_to",
    )
    intermediate_stops = models.JSONField(default=list, blank=True)
    distance_km = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    estimated_duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["origin__name", "destination__name"]
        unique_together = ("agency", "origin", "destination")

    def __str__(self):
        return f"{self.origin} → {self.destination}"