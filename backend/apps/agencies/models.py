import uuid

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Agency(TimeStampedModel):
    class ValidationStatus(models.TextChoices):
        PENDING = "pending", "En attente"
        APPROVED = "approved", "Validée"
        REJECTED = "rejected", "Refusée"
        SUSPENDED = "suspended", "Suspendue"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    logo = models.ImageField(upload_to="agencies/logos/", blank=True, null=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="RD Congo")
    phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    description = models.TextField(blank=True)
    validation_status = models.CharField(
        max_length=20,
        choices=ValidationStatus.choices,
        default=ValidationStatus.PENDING,
    )
    is_active = models.BooleanField(default=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_agencies",
    )
    documents = models.FileField(upload_to="agencies/docs/", blank=True, null=True)

    class Meta:
        verbose_name_plural = "agencies"
        ordering = ["name"]

    def __str__(self):
        return self.name


class AgencyMembership(TimeStampedModel):
    class Role(models.TextChoices):
        AGENCY_ADMIN = "agency_admin", "Directeur / Admin agence"
        COMMERCIAL = "commercial", "Agent commercial"
        COUNTER = "counter", "Caissier / Guichet"
        FLEET = "fleet", "Gestionnaire de flotte"
        CONTROLLER = "controller", "Contrôleur"
        ACCOUNTANT = "accountant", "Comptable"
        DRIVER = "driver", "Chauffeur"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="agency_memberships",
    )
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=32, choices=Role.choices)
    is_active = models.BooleanField(default=True)
    permissions = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ("user", "agency")

    def __str__(self):
        return f"{self.user} @ {self.agency} ({self.role})"

    def has_perm(self, codename: str) -> bool:
        if self.role == self.Role.AGENCY_ADMIN:
            return True
        return bool(self.permissions.get(codename))