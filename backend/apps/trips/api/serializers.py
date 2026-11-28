from rest_framework import serializers

from apps.trips.models import Trip


class TripSerializer(serializers.ModelSerializer):
    agency_name = serializers.CharField(source="agency.name", read_only=True)
    origin = serializers.CharField(source="route.origin.name", read_only=True)
    destination = serializers.CharField(source="route.destination.name", read_only=True)

    class Meta:
        model = Trip
        fields = (
            "id",
            "agency",
            "agency_name",
            "route",
            "origin",
            "destination",
            "bus",
            "driver",
            "departure_date",
            "departure_time",
            "estimated_arrival_time",
            "price",
            "total_seats",
            "available_seats",
            "status",
            "conditions",
        )
        read_only_fields = ("agency", "available_seats")