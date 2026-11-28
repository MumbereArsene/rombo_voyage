from rest_framework import generics, permissions

from apps.agencies.api.serializers import AgencySerializer
from apps.agencies.models import Agency
from apps.core.permissions import IsAgencyMember, IsSuperAdmin


class AgencyListAPIView(generics.ListAPIView):
    serializer_class = AgencySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Agency.objects.filter(
            is_active=True,
            validation_status=Agency.ValidationStatus.APPROVED,
        )


class MyAgencyAPIView(generics.RetrieveAPIView):
    serializer_class = AgencySerializer
    permission_classes = [IsAgencyMember]

    def get_object(self):
        return self.request.agency


class SuperAdminAgencyListAPIView(generics.ListAPIView):
    queryset = Agency.objects.all()
    serializer_class = AgencySerializer
    permission_classes = [IsSuperAdmin]