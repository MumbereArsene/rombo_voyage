from django.contrib import admin

from apps.routes.models import Route


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ("agency", "origin", "destination", "is_active")
    list_filter = ("agency", "is_active")