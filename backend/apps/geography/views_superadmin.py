from django.views.generic import TemplateView

from apps.core.mixins import SuperAdminRequiredMixin
from apps.destinations.models import Destination
from apps.geography.models import City, Country, Province


class GeographyAdminView(SuperAdminRequiredMixin, TemplateView):
    template_name = "superadmin/geography.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["countries"] = Country.objects.all()
        ctx["provinces"] = Province.objects.select_related("country")[:100]
        ctx["cities"] = City.objects.select_related("province")[:100]
        ctx["destinations"] = Destination.objects.all()[:100]
        return ctx