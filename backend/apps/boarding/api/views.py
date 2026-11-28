from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.boarding.services import check_boarding
from apps.core.permissions import IsAgencyMember
from apps.tickets.api.serializers import TicketSerializer


class BoardingCheckAPIView(APIView):
    permission_classes = [IsAgencyMember]

    def post(self, request):
        code = request.data.get("code", "")
        record, ticket = check_boarding(
            agency=request.agency,
            controller=request.user,
            code=code,
        )
        return Response(
            {
                "result": record.result,
                "result_display": record.get_result_display(),
                "ticket": TicketSerializer(ticket).data if ticket else None,
            },
            status=status.HTTP_200_OK,
        )