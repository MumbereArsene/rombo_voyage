from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from apps.agencies.models import Agency, AgencyMembership
from apps.bookings.models import Booking
from apps.bookings.services import create_booking, expire_pending_bookings
from apps.commissions.models import CommissionEntry, CommissionRule
from apps.commissions.services import create_commission_for_sale
from apps.destinations.models import Destination
from apps.fleet.models import Bus
from apps.payments.models import Payment
from apps.payments.services import confirm_payment_from_provider, initiate_payment, verify_webhook_signature
from apps.routes.models import Route
from apps.sales.models import Sale
from apps.seats.services import generate_seats_for_trip
from apps.trips.models import Trip, TripBusAssignment
from django.utils import timezone
from datetime import timedelta


User = get_user_model()


class CommissionFlowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner1", password="x")
        self.agency = Agency.objects.create(name="A1", slug="a1", owner=self.owner)
        AgencyMembership.objects.create(
            user=self.owner, agency=self.agency, role=AgencyMembership.Role.AGENCY_ADMIN
        )
        o = Destination.objects.create(name="Kin", province="Kin")
        d = Destination.objects.create(name="Matadi", province="Kongo")
        self.route = Route.objects.create(agency=self.agency, origin=o, destination=d)
        self.bus = Bus.objects.create(agency=self.agency, plate_number="ABC-1", capacity=4)
        self.trip = Trip.objects.create(
            agency=self.agency,
            route=self.route,
            bus=self.bus,
            departure_date=timezone.localdate() + timedelta(days=2),
            departure_time="08:00",
            price=Decimal("10000"),
            total_seats=4,
            available_seats=4,
            status=Trip.Status.OPEN,
        )
        TripBusAssignment.objects.create(
            agency=self.agency, trip=self.trip, bus=self.bus, capacity=4, is_primary=True
        )
        generate_seats_for_trip(self.trip)
        CommissionRule.objects.create(
            name="fix",
            scope=CommissionRule.Scope.GLOBAL,
            mode=CommissionRule.Mode.FIXED,
            fixed_amount=Decimal("1"),
            priority=1,
        )
        self.traveler = User.objects.create_user("trav1", password="x")

    @override_settings(PAYMENT_STUB=True)
    def test_payment_creates_sale_and_commission(self):
        booking = create_booking(
            trip=self.trip,
            user=self.traveler,
            seat_numbers=["1"],
            passenger_name="Jean",
        )
        payment = initiate_payment(booking=booking, method=Payment.Method.MOBILE_MONEY)
        confirm_payment_from_provider(
            payment_id=payment.id,
            provider_reference=f"STUB-{payment.id}",
            payload={"source": "dev_stub"},
            allow_stub=True,
        )
        sale = Sale.objects.get(booking=booking)
        self.assertEqual(sale.channel, Sale.Channel.ONLINE)
        entry = CommissionEntry.objects.get(booking=booking)
        self.assertEqual(entry.commission_amount, Decimal("1.00"))
        self.assertEqual(entry.status, CommissionEntry.Status.DUE)

    def test_expire_pending_restores_seats(self):
        booking = create_booking(
            trip=self.trip,
            user=self.traveler,
            seat_numbers=["2"],
            passenger_name="Paul",
        )
        booking.expires_at = timezone.now() - timedelta(minutes=1)
        booking.save(update_fields=["expires_at"])
        before = Trip.objects.get(pk=self.trip.pk).available_seats
        expire_pending_bookings()
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.EXPIRED)
        self.assertEqual(Trip.objects.get(pk=self.trip.pk).available_seats, before + 1)

    @override_settings(PAYMENT_STUB=False, PAYMENT_WEBHOOK_SECRET="secret")
    def test_webhook_signature(self):
        body = b'{"payment_id":"x"}'
        bad = verify_webhook_signature(body=body, signature="nope")
        self.assertFalse(bad)
        import hashlib, hmac

        sig = hmac.new(b"secret", body, hashlib.sha256).hexdigest()
        self.assertTrue(verify_webhook_signature(body=body, signature=sig))
