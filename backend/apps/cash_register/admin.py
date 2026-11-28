from django.contrib import admin

from apps.cash_register.models import CashMovement, CashRegister


class MovementInline(admin.TabularInline):
    model = CashMovement
    extra = 0
    readonly_fields = ("kind", "amount", "reference", "created_at")


@admin.register(CashRegister)
class CashRegisterAdmin(admin.ModelAdmin):
    list_display = ("name", "agency", "status", "opened_at", "closed_at", "variance")
    list_filter = ("status", "agency")
    inlines = [MovementInline]


@admin.register(CashMovement)
class CashMovementAdmin(admin.ModelAdmin):
    list_display = ("cash_register", "kind", "amount", "agency", "created_at")
    list_filter = ("kind", "agency")