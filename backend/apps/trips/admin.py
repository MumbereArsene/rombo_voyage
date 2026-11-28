from django.contrib import admin

from apps.trips.models import Trip


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = (
        "route",
        "agency",
        "departure_date",
        "departure_time",
        "price",
        "available_seats",
        "status",
    )
    list_filter = ("status", "agency", "departure_date")