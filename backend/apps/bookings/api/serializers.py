from rest_framework import serializers

from apps.bookings.models import Booking, BookingSeat


class BookingSeatSerializer(serializers.ModelSerializer):
    seat_number = serializers.CharField(source="seat.number", read_only=True)

    class Meta:
        model = BookingSeat
        fields = ("id", "seat", "seat_number", "passenger_name", "price")


class BookingSerializer(serializers.ModelSerializer):
    booking_seats = BookingSeatSerializer(many=True, read_only=True)

    class Meta:
        model = Booking
        fields = (
            "id",
            "reference",
            "agency",
            "trip",
            "traveler",
            "passenger_name",
            "passenger_phone",
            "passenger_email",
            "total_price",
            "status",
            "channel",
            "booking_seats",
            "created_at",
        )
        read_only_fields = ("reference", "agency", "status", "total_price")


class CreateBookingSerializer(serializers.Serializer):
    trip_id = serializers.UUIDField()
    seats = serializers.ListField(child=serializers.CharField(), min_length=1)
    passenger_name = serializers.CharField(max_length=200)
    passenger_phone = serializers.CharField(required=False, allow_blank=True)
    passenger_email = serializers.EmailField(required=False, allow_blank=True)