from django.urls import path

from apps.payments.views import CounterCashPaymentView, PaymentWebhookView, StartPaymentView

app_name = "payments"

urlpatterns = [
    path("start/<uuid:booking_id>/", StartPaymentView.as_view(), name="start"),
    path("cash/<uuid:booking_id>/", CounterCashPaymentView.as_view(), name="cash"),
    path("webhook/", PaymentWebhookView.as_view(), name="webhook"),
]