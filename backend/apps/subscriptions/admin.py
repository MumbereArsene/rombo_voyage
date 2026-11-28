from django.contrib import admin

from apps.subscriptions.models import AgencySubscription, SubscriptionPlan


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_days", "max_buses", "is_active")


@admin.register(AgencySubscription)
class AgencySubscriptionAdmin(admin.ModelAdmin):
    list_display = ("agency", "plan", "status", "starts_at", "ends_at")
    list_filter = ("status",)