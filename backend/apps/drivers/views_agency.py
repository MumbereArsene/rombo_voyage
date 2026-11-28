from django.views.generic import ListView

from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin
from apps.drivers.models import Driver


class AgencyDriverListView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = Driver
    template_name = "agency/drivers.html"
    context_object_name = "drivers"