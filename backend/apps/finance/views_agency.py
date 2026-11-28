from django.views.generic import TemplateView

from apps.core.mixins import AgencyRequiredMixin
from apps.finance.services import agency_revenue_summary


class AgencyFinanceView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/finance.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["summary"] = agency_revenue_summary(self.request.agency)
        return ctx