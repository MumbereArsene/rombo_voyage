from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView

from apps.core.mixins import SuperAdminRequiredMixin
from apps.support.models import SupportTicket


class SupportAdminView(SuperAdminRequiredMixin, ListView):
    model = SupportTicket
    template_name = "superadmin/support.html"
    context_object_name = "tickets"
    paginate_by = 40

    def get_queryset(self):
        return SupportTicket.objects.select_related("user").order_by("-created_at")

    def post(self, request, *args, **kwargs):
        ticket = get_object_or_404(SupportTicket, pk=request.POST.get("ticket_id"))
        status = request.POST.get("status")
        if status in dict(SupportTicket.Status.choices):
            ticket.status = status
            ticket.save(update_fields=["status", "updated_at"])
            messages.success(request, f"Ticket #{ticket.pk} → {ticket.get_status_display()}.")
        return redirect("superadmin:support")
