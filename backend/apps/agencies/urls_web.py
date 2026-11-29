from django.urls import path

from apps.agencies.views import PublicAgencyDetailView

app_name = "agencies_web"

urlpatterns = [
    path("<slug:slug>/", PublicAgencyDetailView.as_view(), name="detail"),
]
