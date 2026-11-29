from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from apps.core.roles import role_allows


class AgencyRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not getattr(request, "agency", None):
            raise PermissionDenied("Aucune agence associée.")
        return super().dispatch(request, *args, **kwargs)


class AgencyRoleRequiredMixin(AgencyRequiredMixin):
    """Require one of `required_roles` or a capability from ROLE_CAPS."""

    required_roles = None
    required_capability = None

    def dispatch(self, request, *args, **kwargs):
        membership = getattr(request, "agency_membership", None)
        if not membership or not membership.is_active:
            raise PermissionDenied("Accès agence refusé.")
        if membership.role == membership.Role.AGENCY_ADMIN:
            return super().dispatch(request, *args, **kwargs)
        if self.required_capability and role_allows(membership.role, self.required_capability):
            return super().dispatch(request, *args, **kwargs)
        if self.required_roles and membership.role in self.required_roles:
            return super().dispatch(request, *args, **kwargs)
        if self.required_roles or self.required_capability:
            raise PermissionDenied("Permissions insuffisantes pour cette action.")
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
        return super().dispatch(request, *args, **kwargs)
