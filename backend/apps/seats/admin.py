from django.contrib import admin

from apps.seats.models import Seat


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ("number", "trip", "status", "locked_until")
    list_filter = ("status",)