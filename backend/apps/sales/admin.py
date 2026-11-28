from django.contrib import admin

from apps.sales.models import Sale


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("reference", "agency", "channel", "amount", "payment_method", "seller", "status")
    list_filter = ("channel", "status", "agency")
    readonly_fields = ("reference", "created_at", "updated_at")