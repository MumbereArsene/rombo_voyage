from django.views.generic import ListView

from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin
from apps.fleet.models import Bus


class AgencyBusListView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = Bus
    template_name = "agency/fleet.html"
    context_object_name = "buses"