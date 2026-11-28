from django.db import transaction
from django.utils import timezone

from apps.boarding.models import BoardingRecord
from apps.tickets.models import Ticket
from apps.tickets.services import verify_ticket_payload


@transaction.atomic
def check_boarding(*, agency, controller, code, expected_trip=None):
    ticket = verify_ticket_payload(code)
    if not ticket:
        record = BoardingRecord.objects.create(
            agency=agency,
            controller=controller,
            result=BoardingRecord.Result.NOT_FOUND,
            raw_code=code,
            trip=expected_trip,
        )
        return record, None

    if expected_trip and ticket.trip_id != expected_trip.id:
        result = BoardingRecord.Result.WRONG_TRIP
    elif ticket.status == Ticket.Status.USED:
        result = BoardingRecord.Result.ALREADY_USED
    elif ticket.status == Ticket.Status.CANCELLED:
        result = BoardingRecord.Result.CANCELLED
    elif ticket.status == Ticket.Status.EXPIRED:
        result = BoardingRecord.Result.EXPIRED
    elif ticket.trip.departure_date < timezone.localdate() and ticket.status != Ticket.Status.ISSUED:
        result = BoardingRecord.Result.EXPIRED
    elif ticket.status == Ticket.Status.ISSUED:
        result = BoardingRecord.Result.VALID
        ticket.status = Ticket.Status.USED
        ticket.save(update_fields=["status", "updated_at"])
    else:
        result = BoardingRecord.Result.CANCELLED

    record = BoardingRecord.objects.create(
        agency=agency,
        ticket=ticket,
        trip=ticket.trip,
        controller=controller,
        result=result,
        raw_code=code,
    )
    return record, ticket