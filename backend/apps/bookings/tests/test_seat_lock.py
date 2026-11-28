from datetime import time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.agencies.models import Agency
from apps.bookings.services import create_booking
from apps.destinations.models import Destination
from apps.fleet.models import Bus
from apps.routes.models import Route
from apps.seats.models import Seat
from apps.seats.services import generate_seats_for_trip, lock_seats
from apps.trips.models import Trip

User = get_user_model()


class SeatConcurrencyTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user("u1", password="pass12345")
        self.user2 = User.objects.create_user("u2", password="pass12345")
        owner = User.objects.create_user("owner", password="pass12345")
        self.agency = Agency.objects.create(
            name="Agence Test",
            slug="agence-test",
            owner=owner,
            validation_status=Agency.ValidationStatus.APPROVED,
        )
        o = Destination.objects.create(name="A")
        d = Destination.objects.create(name="B")
        route = Route.objects.create(agency=self.agency, origin=o, destination=d)
        bus = Bus.objects.create(
            agency=self.agency,
            plate_number="T-1",
            capacity=4,
            seat_layout={"rows": 1, "cols": 4},
        )
        self.trip = Trip.objects.create(
            agency=self.agency,
            route=route,
            bus=bus,
            departure_date=timezone.localdate() + timedelta(days=1),
            departure_time=time(8, 0),
            price=Decimal("10000"),
            total_seats=4,
            available_seats=4,
            status=Trip.Status.OPEN,
        )
        generate_seats_for_trip(self.trip)

    def test_lock_prevents_second_user(self):
        lock_seats(self.trip, ["1"], self.user1)
        with self.assertRaises(ValueError):
            lock_seats(self.trip, ["1"], self.user2)

    def test_booking_occupies_seat(self):
        booking = create_booking(
            trip=self.trip,
            user=self.user1,
            seat_numbers=["2"],
            passenger_name="Test User",
        )
        seat = Seat.objects.get(trip=self.trip, number="2")
        self.assertEqual(seat.status, Seat.Status.RESERVED)
        self.assertEqual(booking.booking_seats.count(), 1)
        self.trip.refresh_from_db()
        self.assertEqual(self.trip.available_seats, 3)