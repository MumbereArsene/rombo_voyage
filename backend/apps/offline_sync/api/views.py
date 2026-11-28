from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.boarding.models import BoardingRecord
from apps.core.permissions import IsAgencyMember
from apps.offline_sync.models import BoardingDevice, OfflineBoardingEvent, OfflineSyncBatch
from apps.tickets.models import Ticket
from apps.trips.models import Trip


class TripOfflineManifestAPIView(APIView):
    """Preload tickets for offline boarding (connected mode prep)."""

    permission_classes = [IsAgencyMember]

    def get(self, request, trip_id):
        trip = Trip.objects.filter(pk=trip_id, agency=request.agency).first()
        if not trip:
            return Response({"detail": "Voyage introuvable"}, status=404)
        tickets = Ticket.objects.filter(trip=trip, agency=request.agency).values(
            "id", "number", "qr_payload", "seat_number", "status", "passenger_name"
        )
        return Response(
            {
                "trip_id": str(trip.id),
                "expires_at": (timezone.now() + timedelta(hours=12)).isoformat(),
                "tickets": list(tickets),
                "note": "Données à chiffrer localement côté appareil. Validation hors ligne = provisoire jusqu'à sync.",
            }
        )


class OfflineSyncAPIView(APIView):
    """Receive offline boarding events — idempotent."""

    permission_classes = [IsAgencyMember]

    def post(self, request):
        device_uid = request.data.get("device_uid")
        trip_id = request.data.get("trip_id")
        events = request.data.get("events") or []
        device = BoardingDevice.objects.filter(
            agency=request.agency, device_uid=device_uid, status=BoardingDevice.Status.ACTIVE
        ).first()
        if not device:
            return Response({"detail": "Appareil non autorisé"}, status=403)
        trip = Trip.objects.filter(pk=trip_id, agency=request.agency).first()
        if not trip:
            return Response({"detail": "Voyage introuvable"}, status=404)

        batch = OfflineSyncBatch.objects.create(
            agency=request.agency,
            device=device,
            trip=trip,
            payload=events,
        )
        conflicts = []
        for ev in events:
            client_id = ev.get("client_event_id")
            if OfflineBoardingEvent.objects.filter(client_event_id=client_id).exists():
                continue
            token = ev.get("ticket_token", "")
            ticket = Ticket.objects.filter(qr_payload=token).first()
            result = ev.get("result", "valid")
            if ticket and ticket.status == Ticket.Status.USED and result == "valid":
                conflicts.append({"client_event_id": client_id, "reason": "already_used_server"})
                result = "already_used"
            OfflineBoardingEvent.objects.create(
                client_event_id=client_id,
                agency=request.agency,
                device=device,
                trip=trip,
                ticket=ticket,
                ticket_token=token,
                controller=request.user,
                result=result,
                is_provisional=False,
                local_checked_at=ev.get("local_checked_at") or timezone.now(),
                server_received_at=timezone.now(),
                sync_batch=batch,
            )
            if ticket and result == "valid" and ticket.status == Ticket.Status.ISSUED:
                ticket.status = Ticket.Status.USED
                ticket.save(update_fields=["status", "updated_at"])
                BoardingRecord.objects.create(
                    agency=request.agency,
                    ticket=ticket,
                    trip=trip,
                    controller=request.user,
                    result=BoardingRecord.Result.VALID,
                    raw_code=token,
                    notes="sync offline",
                )
        batch.conflicts = conflicts
        batch.status = (
            OfflineSyncBatch.Status.CONFLICT if conflicts else OfflineSyncBatch.Status.PROCESSED
        )
        batch.processed_at = timezone.now()
        batch.save()
        device.last_seen_at = timezone.now()
        device.save(update_fields=["last_seen_at"])
        return Response({"batch_id": str(batch.id), "conflicts": conflicts}, status=status.HTTP_200_OK)