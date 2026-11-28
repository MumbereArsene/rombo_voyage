from django.db import models

from apps.core.models import TimeStampedModel


class SubscriptionPlan(TimeStampedModel):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=30)
    max_users = models.PositiveIntegerField(default=5)
    max_buses = models.PositiveIntegerField(default=5)
    max_trips = models.PositiveIntegerField(default=100)
    features = models.JSONField(default=dict, blank=True)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class AgencySubscription(TimeStampedModel):
    class Status(models.TextChoices):
        TRIAL = "trial", "Essai"
        ACTIVE = "active", "Actif"
        PENDING_PAYMENT = "pending_payment", "En attente de paiement"
        EXPIRED = "expired", "Expiré"
        SUSPENDED = "suspended", "Suspendu"
        CANCELLED = "cancelled", "Résilié"

    agency = models.ForeignKey(
        "agencies.Agency", on_delete=models.CASCADE, related_name="subscriptions"
    )
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TRIAL)
    starts_at = models.DateField()
    ends_at = models.DateField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.agency} — {self.plan} ({self.status})"