from django.urls import path

from apps.agencies.views import PublicAgencyDetailView, PublicAgencyListView

app_name = "agencies_web"

urlpatterns = [
    path("", PublicAgencyListView.as_view(), name="list"),
    path("<slug:slug>/", PublicAgencyDetailView.as_view(), name="detail"),
]