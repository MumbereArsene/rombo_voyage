from decimal import Decimal
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.agencies.models import Agency
from apps.boarding.models import BoardingRecord
from apps.boarding.services import check_boarding
from apps.bookings.services import create_booking
from apps.destinations.models import Destination
from apps.fleet.models import Bus
from apps.payments.models import Payment
from apps.payments.services import confirm_payment_from_provider, initiate_payment
from apps.routes.models import Route
from apps.seats.services import generate_seats_for_trip
from apps.tickets.models import Ticket
from apps.trips.models import Trip


User = get_user_model()


class BoardingTenantTests(TestCase):
    def setUp(self):
        self.o1 = User.objects.create_user("o1", password="x")
        self.o2 = User.objects.create_user("o2", password="x")
        self.a1 = Agency.objects.create(name="A1", slug="aa1", owner=self.o1)
        self.a2 = Agency.objects.create(name="A2", slug="aa2", owner=self.o2)
        kin = Destination.objects.create(name="KinX", province="Kin")
        mat = Destination.objects.create(name="MatX", province="Kongo")
        route = Route.objects.create(agency=self.a1, origin=kin, destination=mat)
        bus = Bus.objects.create(agency=self.a1, plate_number="T-1", capacity=2)
        self.trip = Trip.objects.create(
            agency=self.a1,
            route=route,
            bus=bus,
            departure_date=timezone.localdate() + timedelta(days=1),
            departure_time="09:00",
            price=Decimal("5000"),
            total_seats=2,
            available_seats=2,
            status=Trip.Status.OPEN,
        )
        generate_seats_for_trip(self.trip)
        traveler = User.objects.create_user("tv", password="x")
        booking = create_booking(
            trip=self.trip, user=traveler, seat_numbers=["1"], passenger_name="X"
        )
        payment = initiate_payment(booking=booking, method=Payment.Method.CASH)
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=f"CASH-{booking.reference}",
            payload={"channel": "test"},
            allow_stub=True,
        )
        self.ticket = Ticket.objects.get(booking=booking)

    def test_cross_agency_boarding_rejected(self):
        record, _ = check_boarding(
            agency=self.a2,
            controller=self.o2,
            code=self.ticket.number,
            expected_trip=self.trip,
        )
        self.assertEqual(record.result, BoardingRecord.Result.NOT_FOUND)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.ISSUED)

    def test_same_agency_boarding_ok(self):
        record, ticket = check_boarding(
            agency=self.a1,
            controller=self.o1,
            code=self.ticket.qr_payload,
            expected_trip=self.trip,
        )
        self.assertEqual(record.result, BoardingRecord.Result.VALID)
        self.assertEqual(ticket.status, Ticket.Status.USED)
