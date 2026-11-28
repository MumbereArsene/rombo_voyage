from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tickets.api.serializers import TicketSerializer
from apps.tickets.models import Ticket
from apps.tickets.services import verify_ticket_payload


class MyTicketsAPIView(generics.ListAPIView):
    serializer_class = TicketSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Ticket.objects.filter(booking__traveler=self.request.user)


class TicketVerifyAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        ticket = verify_ticket_payload(request.query_params.get("code", ""))
        if not ticket:
            return Response({"valid": False, "reason": "inexistant"}, status=status.HTTP_404_NOT_FOUND)
        return Response(
            {
                "valid": ticket.status == Ticket.Status.ISSUED,
                "ticket": TicketSerializer(ticket).data,
            }
        )