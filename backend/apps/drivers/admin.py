from django.contrib import admin

from apps.drivers.models import Driver


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "agency", "phone", "status")
    list_filter = ("status", "agency")