from celery import shared_task

from apps.bookings.services import expire_pending_bookings
from apps.seats.services import release_expired_locks


@shared_task
def expire_pending_bookings_task():
    expired = expire_pending_bookings()
    locks = release_expired_locks()
    return {"bookings_expired": expired, "locks_released": locks}
