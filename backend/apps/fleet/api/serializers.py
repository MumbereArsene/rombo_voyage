from rest_framework import serializers

from apps.fleet.models import Bus


class BusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bus
        fields = (
            "id",
            "agency",
            "plate_number",
            "brand",
            "model_name",
            "vehicle_type",
            "capacity",
            "seat_layout",
            "photo",
            "status",
            "ownership",
        )
        read_only_fields = ("agency",)