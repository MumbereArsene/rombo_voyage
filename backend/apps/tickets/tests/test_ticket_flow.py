from datetime import time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.agencies.models import Agency
from apps.bookings.services import confirm_booking_paid, create_booking
from apps.destinations.models import Destination
from apps.fleet.models import Bus
from apps.routes.models import Route
from apps.seats.services import generate_seats_for_trip
from apps.tickets.models import Ticket
from apps.tickets.services import verify_ticket_payload
from apps.trips.models import Trip

User = get_user_model()


class TicketFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("buyer", password="pass12345")
        owner = User.objects.create_user("own", password="pass12345")
        agency = Agency.objects.create(
            name="Ag",
            slug="ag",
            owner=owner,
            validation_status=Agency.ValidationStatus.APPROVED,
        )
        o = Destination.objects.create(name="O")
        d = Destination.objects.create(name="D")
        route = Route.objects.create(agency=agency, origin=o, destination=d)
        bus = Bus.objects.create(agency=agency, plate_number="X-1", capacity=4)
        self.trip = Trip.objects.create(
            agency=agency,
            route=route,
            bus=bus,
            departure_date=timezone.localdate() + timedelta(days=2),
            departure_time=time(9, 0),
            price=Decimal("5000"),
            total_seats=4,
            available_seats=4,
            status=Trip.Status.OPEN,
        )
        generate_seats_for_trip(self.trip)

    def test_issue_and_verify(self):
        booking = create_booking(
            trip=self.trip,
            user=self.user,
            seat_numbers=["1"],
            passenger_name="Buyer",
        )
        tickets = confirm_booking_paid(booking)
        self.assertEqual(len(tickets), 1)
        ticket = tickets[0]
        self.assertEqual(ticket.status, Ticket.Status.ISSUED)
        found = verify_ticket_payload(ticket.qr_payload)
        self.assertEqual(found.id, ticket.id)