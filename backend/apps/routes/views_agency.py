from django.views.generic import ListView

from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin
from apps.routes.models import Route


class AgencyRouteListView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = Route
    template_name = "agency/routes.html"
    context_object_name = "routes"