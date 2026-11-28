from django.contrib import admin

from apps.audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "user", "agency", "object_type", "created_at")
    list_filter = ("action", "agency")
    search_fields = ("action", "object_id")