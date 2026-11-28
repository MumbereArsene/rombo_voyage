from django.contrib import admin

from apps.geography.models import City, Country, Province


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active")


@admin.register(Province)
class ProvinceAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "province", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ("province",)