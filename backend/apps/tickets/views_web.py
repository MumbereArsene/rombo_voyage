from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
from django.views.generic import DetailView

from apps.tickets.models import Ticket
from apps.tickets.services import verify_ticket_payload


class TicketDetailView(DetailView):
    model = Ticket
    template_name = "public/ticket_detail.html"
    context_object_name = "ticket"
    slug_field = "number"
    slug_url_kwarg = "number"


class TicketPDFView(View):
    def get(self, request, number):
        ticket = get_object_or_404(Ticket, number=number)
        if ticket.pdf_file:
            response = HttpResponse(ticket.pdf_file.read(), content_type="application/pdf")
            response["Content-Disposition"] = f'attachment; filename="{ticket.number}.pdf"'
            return response
        return HttpResponse("PDF non disponible", status=404)


class TicketVerifyAPIView(View):
    def get(self, request):
        code = request.GET.get("code", "").strip()
        ticket = verify_ticket_payload(code) if code else None
        if not ticket:
            return JsonResponse({"valid": False, "reason": "inexistant"})
        return JsonResponse(
            {
                "valid": ticket.status == Ticket.Status.ISSUED,
                "status": ticket.status,
                "number": ticket.number,
                "passenger": ticket.passenger_name,
                "trip": str(ticket.trip),
                "seat": ticket.seat_number,
                "agency": ticket.agency.name,
            }
        )