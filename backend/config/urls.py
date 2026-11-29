from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponseNotFound
from django.shortcuts import redirect
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.core.views import HealthzView


def django_admin_disabled(request, path=""):
    """L’admin Django n’est plus exposé."""
    return HttpResponseNotFound("Not found")


urlpatterns = [
    path("healthz/", HealthzView.as_view(), name="healthz"),
    # Dashboard admin custom (pas Django admin)
    path("voyageromboadmin/", include("apps.agencies.urls_superadmin")),
    # Ancienne URL custom → nouveau préfixe
    path("superadmin/", lambda request: redirect("/voyageromboadmin/", permanent=False)),
    path(
        "superadmin/<path:path>",
        lambda request, path: redirect(f"/voyageromboadmin/{path}", permanent=False),
    ),
    # Django admin : inaccessible
    path("admin/", django_admin_disabled),
    path("admin/<path:path>", django_admin_disabled),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("agencies/", include("apps.agencies.urls_web")),
    path("traveler/", include("apps.accounts.urls_traveler")),
    path("agency/", include("apps.agencies.urls_agency")),
    path("bookings/", include("apps.bookings.urls_web")),
    path("tickets/", include("apps.tickets.urls_web")),
    path("boarding/", include("apps.boarding.urls_web")),
    path("payments/", include("apps.payments.urls_web")),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("api/v1/", include("apps.core.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
