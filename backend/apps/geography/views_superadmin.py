from django.contrib import messages
from django.shortcuts import redirect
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

    def post(self, request, *args, **kwargs):
        name = (request.POST.get("name") or "").strip()
        province = (request.POST.get("province") or "").strip()
        country = (request.POST.get("country") or "RD Congo").strip()
        if not name:
            messages.error(request, "Nom de destination requis.")
            return redirect("superadmin:geography")
        Destination.objects.get_or_create(
            name=name,
            province=province,
            country=country,
            defaults={"is_active": True},
        )
        messages.success(request, f"Destination « {name} » enregistrée.")
        return redirect("superadmin:geography")
