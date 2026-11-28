from rest_framework import serializers

from apps.agencies.models import Agency, AgencyMembership


class AgencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Agency
        fields = (
            "id",
            "name",
            "slug",
            "logo",
            "address",
            "city",
            "country",
            "phone",
            "email",
            "description",
            "validation_status",
            "is_active",
        )
        read_only_fields = ("id", "validation_status")


class AgencyMembershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgencyMembership
        fields = ("id", "user", "agency", "role", "is_active", "permissions")