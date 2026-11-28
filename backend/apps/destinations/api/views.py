from rest_framework import generics, permissions

from apps.destinations.api.serializers import DestinationSerializer
from apps.destinations.models import Destination


class DestinationListAPIView(generics.ListAPIView):
    queryset = Destination.objects.filter(is_active=True)
    serializer_class = DestinationSerializer
    permission_classes = [permissions.AllowAny]
    search_fields = ["name", "province"]