import uuid

from django.db import models

from apps.core.models import AgencyScopedModel


class Ticket(AgencyScopedModel):
    class Status(models.TextChoices):
        ISSUED = "issued", "Émis"
        USED = "used", "Utilisé"
        CANCELLED = "cancelled", "Annulé"
        EXPIRED = "expired", "Expiré"
        REFUNDED = "refunded", "Remboursé"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    number = models.CharField(max_length=40, unique=True, db_index=True)
    qr_payload = models.CharField(max_length=255, unique=True)
    booking = models.ForeignKey("bookings.Booking", on_delete=models.PROTECT, related_name="tickets")
    booking_seat = models.OneToOneField(
        "bookings.BookingSeat", on_delete=models.PROTECT, related_name="ticket"
    )
    passenger_name = models.CharField(max_length=200)
    seat_number = models.CharField(max_length=10)
    trip = models.ForeignKey("trips.Trip", on_delete=models.PROTECT, related_name="tickets")
    price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ISSUED)
    pdf_file = models.FileField(upload_to="tickets/pdf/", blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.number