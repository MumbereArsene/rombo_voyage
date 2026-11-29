from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
ADMIN_EMAIL = "admin@rombo.voyage"


class Command(BaseCommand):
    help = "Crée (ou assure) le superadmin bootstrap admin / admin123"

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            username=ADMIN_USERNAME,
            defaults={
                "email": ADMIN_EMAIL,
                "user_type": User.UserType.PLATFORM_ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "first_name": "Admin",
                "last_name": "Rombo",
            },
        )

        changed = False
        if created or not admin.has_usable_password():
            admin.set_password(ADMIN_PASSWORD)
            changed = True

        # Garantit les droits admin même si le compte existait déjà
        for field, value in (
            ("is_staff", True),
            ("is_superuser", True),
            ("user_type", User.UserType.PLATFORM_ADMIN),
        ):
            if getattr(admin, field) != value:
                setattr(admin, field, value)
                changed = True

        if changed:
            admin.save()

        if created:
            self.stdout.write(self.style.SUCCESS(f"Admin créé : {ADMIN_USERNAME}"))
        elif changed:
            self.stdout.write(self.style.SUCCESS(f"Admin mis à jour : {ADMIN_USERNAME}"))
        else:
            self.stdout.write(f"Admin déjà présent : {ADMIN_USERNAME}")

        from decimal import Decimal

        from apps.commissions.models import CommissionRule

        rule, rule_created = CommissionRule.objects.get_or_create(
            name="Commission globale par défaut",
            scope=CommissionRule.Scope.GLOBAL,
            channel="",
            defaults={
                "mode": CommissionRule.Mode.FIXED,
                "fixed_amount": Decimal("1.00"),
                "percent": Decimal("0"),
                "priority": 100,
                "is_active": True,
            },
        )
        if rule_created:
            self.stdout.write(self.style.SUCCESS("Règle commission globale créée (1 / billet)"))
