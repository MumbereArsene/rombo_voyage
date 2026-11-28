from celery import shared_task

from apps.seats.services import release_expired_locks


@shared_task
def release_expired_seat_locks():
    return release_expired_locks()