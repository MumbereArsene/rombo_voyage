from django.views.generic import ListView

from apps.core.mixins import TravelerRequiredMixin
from apps.tickets.models import Ticket


class TravelerTicketListView(TravelerRequiredMixin, ListView):
    model = Ticket
    template_name = "traveler/tickets.html"
    context_object_name = "tickets"

    def get_queryset(self):
        return Ticket.objects.filter(booking__traveler=self.request.user).select_related(
            "trip", "agency", "booking"
        )