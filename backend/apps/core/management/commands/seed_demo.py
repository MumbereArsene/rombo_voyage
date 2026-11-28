from datetime import date, timedelta, time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.agencies.models import Agency, AgencyMembership
from apps.destinations.models import Destination
from apps.drivers.models import Driver
from apps.fleet.models import Bus
from apps.geography.models import City, Country, Province
from apps.routes.models import Route
from apps.seats.services import generate_seats_for_trip
from apps.subscriptions.models import AgencySubscription, SubscriptionPlan
from apps.trips.models import Trip

User = get_user_model()


class Command(BaseCommand):
    help = "Seed demo data for Rombo Voyage"

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="superadmin",
            defaults={
                "email": "admin@rombo.local",
                "user_type": User.UserType.PLATFORM_ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "first_name": "Super",
                "last_name": "Admin",
            },
        )
        if not admin.has_usable_password():
            admin.set_password("Admin123!")
            admin.save()

        owner, _ = User.objects.get_or_create(
            username="agence1",
            defaults={
                "email": "agence1@rombo.local",
                "user_type": User.UserType.AGENCY_STAFF,
                "first_name": "Marie",
                "last_name": "Agence",
            },
        )
        if not owner.has_usable_password():
            owner.set_password("Agence123!")
            owner.save()

        traveler, _ = User.objects.get_or_create(
            username="voyageur",
            defaults={
                "email": "voyageur@rombo.local",
                "user_type": User.UserType.TRAVELER,
                "first_name": "Jean",
                "last_name": "Voyageur",
                "phone": "+243800000001",
            },
        )
        if not traveler.has_usable_password():
            traveler.set_password("Voyageur123!")
            traveler.save()

        agency, _ = Agency.objects.get_or_create(
            slug="express-kin",
            defaults={
                "name": "Express Kin",
                "owner": owner,
                "city": "Kinshasa",
                "phone": "+243810000000",
                "email": "contact@expresskin.local",
                "validation_status": Agency.ValidationStatus.APPROVED,
                "description": "Transport interurbain Kinshasa et provinces.",
            },
        )
        AgencyMembership.objects.get_or_create(
            user=owner,
            agency=agency,
            defaults={"role": AgencyMembership.Role.AGENCY_ADMIN},
        )

        plan, _ = SubscriptionPlan.objects.get_or_create(
            name="Starter",
            defaults={
                "price": Decimal("50000"),
                "duration_days": 30,
                "max_users": 10,
                "max_buses": 10,
                "max_trips": 200,
                "commission_rate": Decimal("0"),
            },
        )
        today = timezone.localdate()
        AgencySubscription.objects.get_or_create(
            agency=agency,
            plan=plan,
            defaults={
                "status": AgencySubscription.Status.ACTIVE,
                "starts_at": today,
                "ends_at": today + timedelta(days=30),
            },
        )

        country, _ = Country.objects.get_or_create(code="COD", defaults={"name": "RD Congo"})
        prov_kin, _ = Province.objects.get_or_create(
            country=country, name="Kinshasa", defaults={"slug": "kinshasa"}
        )
        prov_hk, _ = Province.objects.get_or_create(
            country=country, name="Haut-Katanga", defaults={"slug": "haut-katanga"}
        )
        prov_nk, _ = Province.objects.get_or_create(
            country=country, name="Nord-Kivu", defaults={"slug": "nord-kivu"}
        )
        city_kin, _ = City.objects.get_or_create(
            province=prov_kin, name="Kinshasa", defaults={"slug": "kinshasa-ville"}
        )
        city_lub, _ = City.objects.get_or_create(
            province=prov_hk, name="Lubumbashi", defaults={"slug": "lubumbashi"}
        )
        city_goma, _ = City.objects.get_or_create(
            province=prov_nk, name="Goma", defaults={"slug": "goma"}
        )

        kin, _ = Destination.objects.get_or_create(
            name="Kinshasa",
            province="Kinshasa",
            defaults={"country": "RD Congo", "city": city_kin, "slug": "kinshasa"},
        )
        lub, _ = Destination.objects.get_or_create(
            name="Lubumbashi",
            province="Haut-Katanga",
            defaults={"country": "RD Congo", "city": city_lub, "slug": "lubumbashi"},
        )
        goma, _ = Destination.objects.get_or_create(
            name="Goma",
            province="Nord-Kivu",
            defaults={"country": "RD Congo", "city": city_goma, "slug": "goma"},
        )
        for dest in (kin, lub, goma):
            if not dest.slug:
                dest.save()

        route, _ = Route.objects.get_or_create(
            agency=agency,
            origin=kin,
            destination=lub,
            defaults={"estimated_duration_minutes": 720, "distance_km": Decimal("1500")},
        )
        Route.objects.get_or_create(
            agency=agency,
            origin=kin,
            destination=goma,
            defaults={"estimated_duration_minutes": 900},
        )

        bus, _ = Bus.objects.get_or_create(
            agency=agency,
            plate_number="KIN-001-AB",
            defaults={
                "brand": "Yutong",
                "model_name": "ZK6122",
                "vehicle_type": "Confort",
                "capacity": 40,
                "seat_layout": {"rows": 10, "cols": 4},
            },
        )
        driver, _ = Driver.objects.get_or_create(
            agency=agency,
            license_number="PERM-001",
            defaults={
                "first_name": "Patrick",
                "last_name": "Mbuyi",
                "phone": "+243820000000",
                "license_category": "D",
            },
        )

        trip, created = Trip.objects.get_or_create(
            agency=agency,
            route=route,
            departure_date=today + timedelta(days=3),
            departure_time=time(7, 30),
            defaults={
                "bus": bus,
                "driver": driver,
                "price": Decimal("45000"),
                "total_seats": 40,
                "available_seats": 40,
                "status": Trip.Status.OPEN,
                "estimated_arrival_time": time(19, 30),
            },
        )
        if created or not trip.seats.exists():
            generate_seats_for_trip(trip)

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("superadmin / Admin123!")
        self.stdout.write("agence1 / Agence123!")
        self.stdout.write("voyageur / Voyageur123!")