from rest_framework import generics

from apps.core.permissions import IsAgencyMember
from apps.drivers.api.serializers import DriverSerializer
from apps.drivers.models import Driver


class DriverListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = DriverSerializer
    permission_classes = [IsAgencyMember]

    def get_queryset(self):
        return Driver.objects.for_agency(self.request.agency)

    def perform_create(self, serializer):
        serializer.save(agency=self.request.agency)