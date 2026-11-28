from rest_framework import generics, permissions

from apps.core.permissions import IsAgencyMember
from apps.trips.api.serializers import TripSerializer
from apps.trips.models import Trip


class TripSearchAPIView(generics.ListAPIView):
    serializer_class = TripSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Trip.search(
            self.request.query_params.get("origin"),
            self.request.query_params.get("destination"),
            self.request.query_params.get("date"),
            int(self.request.query_params.get("passengers") or 1),
        )


class TripDetailAPIView(generics.RetrieveAPIView):
    queryset = Trip.objects.all()
    serializer_class = TripSerializer
    permission_classes = [permissions.AllowAny]


class AgencyTripListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TripSerializer
    permission_classes = [IsAgencyMember]

    def get_queryset(self):
        return Trip.objects.for_agency(self.request.agency)

    def perform_create(self, serializer):
        total = serializer.validated_data.get("total_seats")
        serializer.save(agency=self.request.agency, available_seats=total)