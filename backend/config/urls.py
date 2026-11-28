from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.core.views import HealthzView

admin.site.site_header = "Rombo Voyage — Administration"
admin.site.site_title = "Rombo Admin"
admin.site.index_title = "Console nationale"
admin.site.site_url = "/superadmin/"

urlpatterns = [
    path("healthz/", HealthzView.as_view(), name="healthz"),
    # Accès réservé aux administrateurs plateforme (pas le login public)
    path("voyageromboadmin/", admin.site.urls),
    path("admin/", lambda request: redirect("/voyageromboadmin/", permanent=False)),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("agencies/", include("apps.agencies.urls_web")),
    path("traveler/", include("apps.accounts.urls_traveler")),
    path("agency/", include("apps.agencies.urls_agency")),
    path("superadmin/", include("apps.agencies.urls_superadmin")),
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