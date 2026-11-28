from django.contrib import admin

from apps.fleet.models import Bus


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ("plate_number", "agency", "capacity", "status", "ownership")
    list_filter = ("status", "ownership", "agency")