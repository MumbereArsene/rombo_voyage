from django.contrib import admin

from apps.destinations.models import Destination


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("name", "province", "country", "is_active")
    list_filter = ("country", "is_active")
    search_fields = ("name", "province")