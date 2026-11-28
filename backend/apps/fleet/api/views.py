from rest_framework import generics

from apps.core.permissions import IsAgencyMember
from apps.fleet.api.serializers import BusSerializer
from apps.fleet.models import Bus


class BusListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = BusSerializer
    permission_classes = [IsAgencyMember]

    def get_queryset(self):
        return Bus.objects.for_agency(self.request.agency)

    def perform_create(self, serializer):
        serializer.save(agency=self.request.agency)