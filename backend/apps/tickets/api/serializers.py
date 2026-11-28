from rest_framework import serializers

from apps.tickets.models import Ticket


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = (
            "id",
            "number",
            "qr_payload",
            "agency",
            "booking",
            "passenger_name",
            "seat_number",
            "trip",
            "price",
            "status",
            "created_at",
        )