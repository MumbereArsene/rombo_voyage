from rest_framework import generics

from apps.core.permissions import IsAgencyMember
from apps.routes.api.serializers import RouteSerializer
from apps.routes.models import Route


class RouteListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = RouteSerializer
    permission_classes = [IsAgencyMember]

    def get_queryset(self):
        return Route.objects.for_agency(self.request.agency)

    def perform_create(self, serializer):
        serializer.save(agency=self.request.agency)