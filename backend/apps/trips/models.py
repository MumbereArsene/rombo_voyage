import uuid

from django.core.exceptions import ValidationError
from django.db import models
from apps.core.models import AgencyScopedModel

# Correspondances futures (désactivées V1) — import léger pour migrations ultérieures
# from apps.trips.models_future import TransportProvider, TripSegment  # noqa: F401


class Trip(AgencyScopedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        SCHEDULED = "scheduled", "Programmé"
        OPEN = "open", "Ouvert à la réservation"
        FULL = "full", "Complet"
        IN_PROGRESS = "in_progress", "En cours"
        COMPLETED = "completed", "Terminé"
        CANCELLED = "cancelled", "Annulé"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    route = models.ForeignKey("routes.Route", on_delete=models.PROTECT, related_name="trips")
    bus = models.ForeignKey(
        "fleet.Bus", on_delete=models.PROTECT, related_name="trips", null=True, blank=True
    )
    driver = models.ForeignKey(
        "drivers.Driver", on_delete=models.SET_NULL, related_name="trips", null=True, blank=True
    )
    departure_date = models.DateField()
    departure_time = models.TimeField()
    estimated_arrival_time = models.TimeField(null=True, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    conditions = models.TextField(blank=True)

    class Meta:
        ordering = ["departure_date", "departure_time"]
        indexes = [
            models.Index(fields=["departure_date", "status"]),
            models.Index(fields=["agency", "departure_date"]),
        ]

    def __str__(self):
        return f"{self.route} — {self.departure_date} {self.departure_time}"

    def clean(self):
        if self.bus_id and self.departure_date and self.departure_time:
            conflict = (
                Trip.objects.filter(bus=self.bus, departure_date=self.departure_date)
                .exclude(pk=self.pk)
                .exclude(status=Trip.Status.CANCELLED)
                .filter(departure_time=self.departure_time)
            )
            if conflict.exists():
                raise ValidationError("Ce bus est déjà affecté à un autre voyage incompatible.")

    def save(self, *args, **kwargs):
        if self.available_seats is None:
            self.available_seats = self.total_seats
        return super().save(*args, **kwargs)

    def refresh_capacity_from_assignments(self):
        assignments = list(self.bus_assignments.all())
        if not assignments:
            return
        total = sum(a.capacity for a in assignments)
        occupied = sum(a.sold_seats + a.reserved_seats for a in assignments)
        self.total_seats = total
        self.available_seats = max(0, total - occupied)
        self.save(update_fields=["total_seats", "available_seats", "updated_at"])

    @classmethod
    def search(cls, origin_id=None, destination_id=None, date=None, passengers=1):
        qs = cls.objects.filter(
            status__in=[cls.Status.OPEN, cls.Status.SCHEDULED],
            available_seats__gte=passengers,
        ).select_related("agency", "route", "route__origin", "route__destination", "bus")
        if origin_id:
            qs = qs.filter(route__origin_id=origin_id)
        if destination_id:
            qs = qs.filter(route__destination_id=destination_id)
        if date:
            qs = qs.filter(departure_date=date)
        return qs


class TripBusAssignment(AgencyScopedModel):
    """Multiple buses can be assigned to the same departure (Trip)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="bus_assignments")
    bus = models.ForeignKey("fleet.Bus", on_delete=models.PROTECT, related_name="trip_assignments")
    driver = models.ForeignKey(
        "drivers.Driver",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trip_assignments",
    )
    capacity = models.PositiveIntegerField()
    reserved_seats = models.PositiveIntegerField(default=0)
    sold_seats = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta:
        unique_together = ("trip", "bus")
        ordering = ["-is_primary", "created_at"]

    def __str__(self):
        return f"{self.trip_id} / {self.bus}"

    @property
    def available_seats(self):
        return max(0, self.capacity - self.reserved_seats - self.sold_seats)

    def clean(self):
        if self.bus_id and self.agency_id and self.bus.agency_id != self.agency_id:
            raise ValidationError("Le bus doit appartenir à l’agence du voyage.")
        if self.trip_id and self.agency_id and self.trip.agency_id != self.agency_id:
            raise ValidationError("Affectation hors agence du voyage.")