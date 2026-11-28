from django.contrib import admin

from apps.bookings.models import Booking, BookingSeat


class BookingSeatInline(admin.TabularInline):
    model = BookingSeat
    extra = 0


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("reference", "agency", "trip", "passenger_name", "status", "total_price")
    list_filter = ("status", "agency", "channel")
    inlines = [BookingSeatInline]