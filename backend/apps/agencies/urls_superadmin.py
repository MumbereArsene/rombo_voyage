from django.urls import path

from apps.accounts.views import AdminLoginView, AdminLogoutView
from apps.agencies.views import (
    SuperAdminAgencyCreateView,
    SuperAdminAgencyListView,
    SuperAdminDashboardView,
)
from apps.audit.views_superadmin import AuditLogListView
from apps.geography.views_superadmin import GeographyAdminView
from apps.reviews.views import SuperAdminReviewsView
from apps.subscriptions.views_superadmin import SubscriptionPlanListView
from apps.support.views_superadmin import SupportAdminView

app_name = "superadmin"

urlpatterns = [
    path("login/", AdminLoginView.as_view(), name="login"),
    path("logout/", AdminLogoutView.as_view(), name="logout"),
    path("", SuperAdminDashboardView.as_view(), name="dashboard"),
    path("agencies/", SuperAdminAgencyListView.as_view(), name="agencies"),
    path("agencies/create/", SuperAdminAgencyCreateView.as_view(), name="agency_create"),
    path("geography/", GeographyAdminView.as_view(), name="geography"),
    path("subscriptions/", SubscriptionPlanListView.as_view(), name="subscriptions"),
    path("reviews/", SuperAdminReviewsView.as_view(), name="reviews"),
    path("support/", SupportAdminView.as_view(), name="support"),
    path("audit/", AuditLogListView.as_view(), name="audit"),
]