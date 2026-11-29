from django.urls import path

from apps.accounts.views import AdminLoginView, AdminLogoutView
from apps.agencies.views import (
    SuperAdminAgencyCreateView,
    SuperAdminAgencyListView,
    SuperAdminAgencyStatusView,
    SuperAdminAgencyUpdateView,
    SuperAdminDashboardView,
)
from apps.audit.views_superadmin import AuditLogListView
from apps.commissions.views_superadmin import (
    SuperAdminCommissionRuleCreateView,
    SuperAdminCommissionsView,
    SuperAdminSettlementCreateView,
    SuperAdminSettlementsListView,
)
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
    path("agencies/<uuid:pk>/edit/", SuperAdminAgencyUpdateView.as_view(), name="agency_edit"),
    path("agencies/<uuid:pk>/status/", SuperAdminAgencyStatusView.as_view(), name="agency_status"),
    path("geography/", GeographyAdminView.as_view(), name="geography"),
    path("subscriptions/", SubscriptionPlanListView.as_view(), name="subscriptions"),
    path("reviews/", SuperAdminReviewsView.as_view(), name="reviews"),
    path("support/", SupportAdminView.as_view(), name="support"),
    path("commissions/", SuperAdminCommissionsView.as_view(), name="commissions"),
    path("commissions/rules/create/", SuperAdminCommissionRuleCreateView.as_view(), name="commission_rule_create"),
    path("commissions/settlements/", SuperAdminSettlementsListView.as_view(), name="settlements"),
    path("commissions/settlements/create/", SuperAdminSettlementCreateView.as_view(), name="settlement_create"),
    path("audit/", AuditLogListView.as_view(), name="audit"),
]
