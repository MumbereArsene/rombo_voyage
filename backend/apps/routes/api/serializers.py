from rest_framework import serializers

from apps.routes.models import Route


class RouteSerializer(serializers.ModelSerializer):
    origin_name = serializers.CharField(source="origin.name", read_only=True)
    destination_name = serializers.CharField(source="destination.name", read_only=True)

    class Meta:
        model = Route
        fields = (
            "id",
            "agency",
            "origin",
            "destination",
            "origin_name",
            "destination_name",
            "intermediate_stops",
            "distance_km",
            "estimated_duration_minutes",
            "description",
            "is_active",
        )
        read_only_fields = ("agency",)