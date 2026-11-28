from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_platform_admin", False))


class IsAgencyMember(BasePermission):
    def has_permission(self, request, view):
        return bool(getattr(request, "agency", None) and request.user.is_authenticated)


class IsAgencyAdmin(BasePermission):
    def has_permission(self, request, view):
        membership = getattr(request, "agency_membership", None)
        return bool(membership and membership.role == "agency_admin")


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