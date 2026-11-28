from django.contrib import admin

from apps.finance.models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("category", "agency", "amount", "incurred_on")
    list_filter = ("agency", "category")