from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class AgencyRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not getattr(request, "agency", None):
            raise PermissionDenied("Aucune agence associée.")
        return super().dispatch(request, *args, **kwargs)


class AgencyQuerysetMixin:
    agency_field = "agency"

    def get_queryset(self):
        qs = super().get_queryset()
        agency = getattr(self.request, "agency", None)
        if agency is None:
            return qs.none()
        return qs.filter(**{self.agency_field: agency})


class SuperAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "/voyageromboadmin/login/"

    def test_func(self):
        user = self.request.user
        return bool(
            getattr(user, "is_platform_admin", False) or getattr(user, "is_superuser", False)
        )


class TravelerRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return self.handle_no_permission()
        if getattr(user, "is_platform_admin", False):
            return super().dispatch(request, *args, **kwargs)
        # Travelers are users without agency staff role, or with traveler flag
        return super().dispatch(request, *args, **kwargs)