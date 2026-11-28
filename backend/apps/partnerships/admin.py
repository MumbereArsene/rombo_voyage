from django.contrib import admin

from apps.partnerships.models import Partnership


@admin.register(Partnership)
class PartnershipAdmin(admin.ModelAdmin):
    list_display = ("agency", "partner_agency", "status", "revenue_share_percent")
    list_filter = ("status",)