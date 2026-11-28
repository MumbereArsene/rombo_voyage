from django.db import models

from apps.core.models import AgencyScopedModel


class Bus(AgencyScopedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Actif"
        MAINTENANCE = "maintenance", "Maintenance"
        RETIRED = "retired", "Retiré"

    class Ownership(models.TextChoices):
        OWNED = "owned", "Propriété"
        PARTNER = "partner", "Partenaire"

    plate_number = models.CharField(max_length=32)
    brand = models.CharField(max_length=64, blank=True)
    model_name = models.CharField(max_length=64, blank=True)
    vehicle_type = models.CharField(max_length=64, blank=True)
    capacity = models.PositiveIntegerField()
    seat_layout = models.JSONField(
        default=dict,
        blank=True,
        help_text='Ex: {"rows": 10, "cols": 4, "aisle_after": 1}',
    )
    photo = models.ImageField(upload_to="fleet/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    ownership = models.CharField(
        max_length=20, choices=Ownership.choices, default=Ownership.OWNED
    )
    documents = models.FileField(upload_to="fleet/docs/", blank=True, null=True)

    class Meta:
        unique_together = ("agency", "plate_number")
        ordering = ["plate_number"]
        verbose_name_plural = "buses"

    def __str__(self):
        return f"{self.plate_number} ({self.capacity} places)"