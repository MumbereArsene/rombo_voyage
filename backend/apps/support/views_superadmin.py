from django.views.generic import ListView

from apps.core.mixins import SuperAdminRequiredMixin
from apps.support.models import SupportTicket


class SupportAdminView(SuperAdminRequiredMixin, ListView):
    model = SupportTicket
    template_name = "superadmin/support.html"
    context_object_name = "tickets"
    paginate_by = 40