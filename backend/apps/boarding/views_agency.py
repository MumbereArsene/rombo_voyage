from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import TemplateView

from apps.boarding.services import check_boarding
from apps.core.mixins import AgencyRoleRequiredMixin
from apps.trips.models import Trip


class BoardingScanView(AgencyRoleRequiredMixin, TemplateView):
    template_name = "agency/boarding.html"
    required_capability = "boarding"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["trips"] = (
            Trip.objects.for_agency(self.request.agency)
            .filter(status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED, Trip.Status.IN_PROGRESS])
            .order_by("departure_date", "departure_time")[:50]
        )
        return ctx

    def post(self, request, *args, **kwargs):
        code = request.POST.get("code", "").strip()
        trip_id = request.POST.get("trip_id")
        trip = get_object_or_404(Trip, pk=trip_id, agency=request.agency) if trip_id else None
        if not trip:
            messages.error(request, "Sélectionnez le voyage à contrôler.")
            return redirect("agency:boarding")
        record, ticket = check_boarding(
            agency=request.agency,
            controller=request.user,
            code=code,
            expected_trip=trip,
        )
        if record.result == "valid":
            messages.success(
                request,
                f"Billet valide — {ticket.passenger_name} siège {ticket.seat_number}",
            )
        else:
            messages.error(request, f"Contrôle: {record.get_result_display()}")
        return redirect("agency:boarding")
