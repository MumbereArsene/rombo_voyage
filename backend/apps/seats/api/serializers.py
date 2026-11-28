from rest_framework import serializers

from apps.seats.models import Seat


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = (
            "id",
            "trip",
            "bus",
            "number",
            "row",
            "column",
            "status",
            "locked_until",
        )