from django.views.generic import ListView

from apps.audit.models import AuditLog
from apps.core.mixins import SuperAdminRequiredMixin


class AuditLogListView(SuperAdminRequiredMixin, ListView):
    model = AuditLog
    template_name = "superadmin/audit.html"
    context_object_name = "logs"
    paginate_by = 50