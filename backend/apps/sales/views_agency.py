from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, TemplateView

from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin, AgencyRoleRequiredMixin
from apps.payments.models import Payment
from apps.sales.models import Sale
from apps.sales.services import create_counter_sale
from apps.seats.models import Seat
from apps.trips.models import Trip


class CounterSaleView(AgencyRoleRequiredMixin, TemplateView):
    template_name = "agency/counter_sale.html"
    required_capability = "counter"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        agency = self.request.agency
        trips = Trip.objects.for_agency(agency).filter(
            status__in=[Trip.Status.OPEN, Trip.Status.SCHEDULED]
        ).select_related("route", "route__origin", "route__destination")
        ctx["trips"] = trips
        trip_id = self.request.GET.get("trip")
        if trip_id:
            trip = get_object_or_404(Trip, pk=trip_id, agency=agency)
            ctx["selected_trip"] = trip
            ctx["seats"] = Seat.objects.filter(trip=trip).order_by("row", "column")
        ctx["payment_methods"] = Payment.Method.choices
        return ctx

    def post(self, request, *args, **kwargs):
        trip = get_object_or_404(Trip, pk=request.POST.get("trip_id"), agency=request.agency)
        seats = [s.strip() for s in request.POST.get("seats", "").split(",") if s.strip()]
        try:
            sale = create_counter_sale(
                agency=request.agency,
                agent=request.user,
                trip=trip,
                seat_numbers=seats,
                passenger_name=request.POST.get("passenger_name", "").strip(),
                passenger_phone=request.POST.get("passenger_phone", "").strip(),
                payment_method=request.POST.get("payment_method", Payment.Method.CASH),
            )
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect(f"{request.path}?trip={trip.pk}")
        messages.success(request, f"Vente {sale.reference} confirmée. Billet émis.")
        ticket = sale.booking.tickets.first()
        if ticket:
            return redirect("tickets:detail", number=ticket.number)
        return redirect("agency:sales_history")


class AgencySalesHistoryView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = Sale
    template_name = "agency/sales_history.html"
    context_object_name = "sales"
    paginate_by = 30