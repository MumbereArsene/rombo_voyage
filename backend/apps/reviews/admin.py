from django.contrib import admin

from apps.reviews.models import Review, ReviewReport, ReviewResponse


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("agency", "traveler", "rating", "status", "created_at")
    list_filter = ("status", "rating")


@admin.register(ReviewResponse)
class ReviewResponseAdmin(admin.ModelAdmin):
    list_display = ("review", "agency", "created_at")


@admin.register(ReviewReport)
class ReviewReportAdmin(admin.ModelAdmin):
    list_display = ("review", "status", "created_at")
    list_filter = ("status",)