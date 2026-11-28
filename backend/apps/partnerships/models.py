from django.db import models

from apps.core.models import TimeStampedModel


class Partnership(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        ACTIVE = "active", "Actif"
        SUSPENDED = "suspended", "Suspendu"
        ENDED = "ended", "Terminé"

    agency = models.ForeignKey(
        "agencies.Agency", on_delete=models.CASCADE, related_name="partnerships_owned"
    )
    partner_agency = models.ForeignKey(
        "agencies.Agency", on_delete=models.CASCADE, related_name="partnerships_received"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    revenue_share_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    terms = models.TextField(blank=True)

    class Meta:
        unique_together = ("agency", "partner_agency")

    def __str__(self):
        return f"{self.agency} ↔ {self.partner_agency}"