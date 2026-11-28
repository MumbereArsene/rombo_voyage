from django.contrib import admin

from apps.offline_sync.models import BoardingDevice, OfflineBoardingEvent, OfflineSyncBatch


@admin.register(BoardingDevice)
class BoardingDeviceAdmin(admin.ModelAdmin):
    list_display = ("name", "agency", "device_uid", "status", "assigned_trip")
    list_filter = ("status", "agency")


@admin.register(OfflineSyncBatch)
class OfflineSyncBatchAdmin(admin.ModelAdmin):
    list_display = ("id", "agency", "device", "trip", "status", "received_at")


@admin.register(OfflineBoardingEvent)
class OfflineBoardingEventAdmin(admin.ModelAdmin):
    list_display = ("client_event_id", "result", "is_provisional", "local_checked_at")