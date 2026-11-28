from django.urls import path

from apps.boarding.views_agency import BoardingScanView

app_name = "boarding"

urlpatterns = [
    path("scan/", BoardingScanView.as_view(), name="scan"),
]