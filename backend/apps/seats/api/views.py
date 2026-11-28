from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.seats.api.serializers import SeatSerializer
from apps.seats.models import Seat
from apps.seats.services import lock_seats
from apps.trips.models import Trip


class TripSeatsAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, trip_id):
        seats = Seat.objects.filter(trip_id=trip_id).order_by("row", "column")
        for s in seats:
            if s.status == Seat.Status.LOCKED:
                s.release_lock_if_expired()
        return Response(SeatSerializer(seats, many=True).data)


class LockSeatsAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, trip_id):
        numbers = request.data.get("seats") or []
        try:
            trip = Trip.objects.get(pk=trip_id)
            seats = lock_seats(trip, numbers, request.user)
        except (Trip.DoesNotExist, ValueError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(SeatSerializer(seats, many=True).data)