from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.agencies.models import Agency, AgencyMembership
from apps.destinations.models import Destination
from apps.fleet.models import Bus
from apps.routes.models import Route

User = get_user_model()


class AgencyIsolationTests(TestCase):
    def setUp(self):
        self.owner_a = User.objects.create_user("owner_a", password="pass12345")
        self.owner_b = User.objects.create_user("owner_b", password="pass12345")
        self.agency_a = Agency.objects.create(
            name="Agence A",
            slug="agence-a",
            owner=self.owner_a,
            validation_status=Agency.ValidationStatus.APPROVED,
        )
        self.agency_b = Agency.objects.create(
            name="Agence B",
            slug="agence-b",
            owner=self.owner_b,
            validation_status=Agency.ValidationStatus.APPROVED,
        )
        AgencyMembership.objects.create(
            user=self.owner_a,
            agency=self.agency_a,
            role=AgencyMembership.Role.AGENCY_ADMIN,
        )
        AgencyMembership.objects.create(
            user=self.owner_b,
            agency=self.agency_b,
            role=AgencyMembership.Role.AGENCY_ADMIN,
        )
        origin = Destination.objects.create(name="VilleX")
        dest = Destination.objects.create(name="VilleY")
        self.route_a = Route.objects.create(
            agency=self.agency_a, origin=origin, destination=dest
        )
        Bus.objects.create(agency=self.agency_a, plate_number="AA-1", capacity=20)
        Bus.objects.create(agency=self.agency_b, plate_number="BB-1", capacity=30)

    def test_bus_queryset_scoped(self):
        self.assertEqual(Bus.objects.for_agency(self.agency_a).count(), 1)
        self.assertEqual(Bus.objects.for_agency(self.agency_b).count(), 1)
        self.assertFalse(
            Bus.objects.for_agency(self.agency_a).filter(plate_number="BB-1").exists()
        )

    def test_route_belongs_to_agency(self):
        self.assertEqual(self.route_a.agency_id, self.agency_a.id)
        self.assertEqual(Route.objects.for_agency(self.agency_b).count(), 0)