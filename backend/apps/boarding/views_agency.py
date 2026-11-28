from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import TemplateView

from apps.boarding.services import check_boarding
from apps.core.mixins import AgencyRequiredMixin


class BoardingScanView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/boarding.html"

    def post(self, request, *args, **kwargs):
        code = request.POST.get("code", "").strip()
        record, ticket = check_boarding(
            agency=request.agency,
            controller=request.user,
            code=code,
        )
        if record.result == "valid":
            messages.success(request, f"Billet valide — {ticket.passenger_name} siège {ticket.seat_number}")
        else:
            messages.error(request, f"Contrôle: {record.get_result_display()}")
        return redirect("agency:boarding")