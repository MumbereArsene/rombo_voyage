from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.api.serializers import BookingSerializer, CreateBookingSerializer
from apps.bookings.models import Booking
from apps.bookings.services import create_booking
from apps.core.permissions import IsAgencyMember
from apps.trips.models import Trip


class CreateBookingAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = CreateBookingSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        try:
            trip = Trip.objects.get(pk=data["trip_id"])
            booking = create_booking(
                trip=trip,
                user=request.user,
                seat_numbers=data["seats"],
                passenger_name=data["passenger_name"],
                passenger_phone=data.get("passenger_phone", ""),
                passenger_email=data.get("passenger_email", ""),
            )
        except (Trip.DoesNotExist, ValueError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class MyBookingsAPIView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(traveler=self.request.user)


class AgencyBookingsAPIView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAgencyMember]

    def get_queryset(self):
        return Booking.objects.for_agency(self.request.agency)