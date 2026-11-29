from rest_framework import serializers

from apps.drivers.models import Driver
from apps.fleet.models import Bus
from apps.routes.models import Route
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

    def validate(self, attrs):
        request = self.context.get("request")
        agency = getattr(request, "agency", None) if request else None
        route = attrs.get("route") or getattr(self.instance, "route", None)
        bus = attrs.get("bus") if "bus" in attrs else getattr(self.instance, "bus", None)
        driver = attrs.get("driver") if "driver" in attrs else getattr(self.instance, "driver", None)

        if agency:
            if route and route.agency_id != agency.id:
                raise serializers.ValidationError({"route": "Trajet hors agence."})
            if bus and bus.agency_id != agency.id:
                raise serializers.ValidationError({"bus": "Bus hors agence."})
            if driver and driver.agency_id != agency.id:
                raise serializers.ValidationError({"driver": "Chauffeur hors agence."})
        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        trip = Trip.objects.create(agency=request.agency, **validated_data)
        return trip
