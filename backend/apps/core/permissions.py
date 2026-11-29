from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.core.roles import role_allows


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (getattr(user, "is_platform_admin", False) or user.is_superuser)
        )


class IsAgencyMember(BasePermission):
    def has_permission(self, request, view):
        return bool(getattr(request, "agency", None) and request.user.is_authenticated)


class IsAgencyAdmin(BasePermission):
    def has_permission(self, request, view):
        membership = getattr(request, "agency_membership", None)
        return bool(membership and membership.role == "agency_admin")


class HasAgencyRole(BasePermission):
    def has_permission(self, request, view):
        if not getattr(request, "agency", None) or not request.user.is_authenticated:
            return False
        membership = getattr(request, "agency_membership", None)
        if not membership:
            return False
        if membership.role == "agency_admin":
            return True
        capability = getattr(view, "required_capability", None)
        if capability:
            return role_allows(membership.role, capability)
        roles = getattr(view, "required_roles", None)
        if roles:
            return membership.role in roles
        return True


class AgencyObjectPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        agency = getattr(request, "agency", None)
        obj_agency_id = getattr(obj, "agency_id", None)
        if obj_agency_id is None and hasattr(obj, "agency"):
            obj_agency_id = getattr(obj.agency, "id", None)
        return agency is not None and obj_agency_id == agency.id


class ReadOnlyOrAgencyMember(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(getattr(request, "agency", None))
