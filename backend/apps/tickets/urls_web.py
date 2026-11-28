from django.urls import path

from apps.tickets.views_web import TicketDetailView, TicketPDFView, TicketVerifyAPIView

app_name = "tickets"

urlpatterns = [
    path("verify.json", TicketVerifyAPIView.as_view(), name="verify_json"),
    path("<str:number>/", TicketDetailView.as_view(), name="detail"),
    path("<str:number>/pdf/", TicketPDFView.as_view(), name="pdf"),
]