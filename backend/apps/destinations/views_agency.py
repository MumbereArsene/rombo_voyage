from django.views.generic import ListView

from apps.core.mixins import AgencyRequiredMixin
from apps.destinations.models import Destination


class AgencyDestinationListView(AgencyRequiredMixin, ListView):
    model = Destination
    template_name = "agency/destinations.html"
    context_object_name = "destinations"

    def get_queryset(self):
        return Destination.objects.filter(is_active=True)