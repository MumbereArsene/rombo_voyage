from django.contrib import admin

from apps.agencies.models import Agency, AgencyMembership


class MembershipInline(admin.TabularInline):
    model = AgencyMembership
    extra = 0


@admin.register(Agency)
class AgencyAdmin(admin.ModelAdmin):
    list_display = ("name", "validation_status", "is_active", "city", "created_at")
    list_filter = ("validation_status", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [MembershipInline]


@admin.register(AgencyMembership)
class AgencyMembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "agency", "role", "is_active")
    list_filter = ("role", "is_active")