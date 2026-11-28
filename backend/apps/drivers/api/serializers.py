from rest_framework import serializers

from apps.drivers.models import Driver


class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = (
            "id",
            "agency",
            "first_name",
            "last_name",
            "phone",
            "photo",
            "license_number",
            "license_category",
            "license_expiry",
            "status",
        )
        read_only_fields = ("agency",)