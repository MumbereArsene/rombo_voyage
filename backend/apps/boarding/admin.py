from django.contrib import admin

from apps.boarding.models import BoardingRecord


@admin.register(BoardingRecord)
class BoardingRecordAdmin(admin.ModelAdmin):
    list_display = ("result", "ticket", "agency", "controller", "created_at")
    list_filter = ("result", "agency")