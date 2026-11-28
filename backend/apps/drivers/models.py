from django.db import models

from apps.core.models import AgencyScopedModel


class Driver(AgencyScopedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Actif"
        INACTIVE = "inactive", "Inactif"
        SUSPENDED = "suspended", "Suspendu"

    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=32)
    photo = models.ImageField(upload_to="drivers/", blank=True, null=True)
    license_number = models.CharField(max_length=64)
    license_category = models.CharField(max_length=16, blank=True)
    license_expiry = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"