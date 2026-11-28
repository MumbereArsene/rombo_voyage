from django.contrib import admin

from apps.payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "booking", "agency", "method", "amount", "status", "paid_at")
    list_filter = ("status", "method", "agency")