from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import ListView
from django.utils import timezone

from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin
from apps.offline_sync.models import BoardingDevice


class BoardingDevicesView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = BoardingDevice
    template_name = "agency/devices.html"
    context_object_name = "devices"

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        if action == "register":
            BoardingDevice.objects.create(
                agency=request.agency,
                name=request.POST.get("name", "Appareil")[:120],
                device_uid=request.POST.get("device_uid", "")[:128],
                status=BoardingDevice.Status.ACTIVE,
                registered_by=request.user,
                last_seen_at=timezone.now(),
            )
            messages.success(request, "Appareil enregistré.")
        return redirect("agency:devices")