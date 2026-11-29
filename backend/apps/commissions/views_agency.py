from django.views.generic import ListView, TemplateView

from apps.commissions.models import CommissionEntry, CommissionSettlement
from apps.commissions.services import agency_commission_balance
from apps.core.mixins import AgencyRoleRequiredMixin


class AgencyCommissionsView(AgencyRoleRequiredMixin, TemplateView):
    template_name = "agency/commissions.html"
    required_capability = "commissions"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        agency = self.request.agency
        ctx["balance"] = agency_commission_balance(agency)
        ctx["entries"] = CommissionEntry.objects.filter(agency=agency).order_by("-created_at")[:100]
        ctx["settlements"] = CommissionSettlement.objects.filter(agency=agency).order_by("-created_at")[:50]
        return ctx
