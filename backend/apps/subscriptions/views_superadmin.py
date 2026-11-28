from django.views.generic import ListView

from apps.core.mixins import SuperAdminRequiredMixin
from apps.subscriptions.models import SubscriptionPlan


class SubscriptionPlanListView(SuperAdminRequiredMixin, ListView):
    model = SubscriptionPlan
    template_name = "superadmin/subscriptions.html"
    context_object_name = "plans"