from django.core.management.base import BaseCommand

from apps.bookings.services import expire_pending_bookings
from apps.seats.services import release_expired_locks


class Command(BaseCommand):
    help = "Expire les réservations PENDING et libère les locks sièges"

    def handle(self, *args, **options):
        expired = expire_pending_bookings()
        locks = release_expired_locks()
        self.stdout.write(self.style.SUCCESS(f"Bookings expirés: {expired}, locks libérés: {locks}"))
