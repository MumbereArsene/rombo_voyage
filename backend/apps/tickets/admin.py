from django.contrib import admin

from apps.tickets.models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("number", "passenger_name", "agency", "trip", "seat_number", "status")
    list_filter = ("status", "agency")
    search_fields = ("number", "passenger_name", "qr_payload")