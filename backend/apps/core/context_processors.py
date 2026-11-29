from django.conf import settings

from apps.core.roles import ROLE_CAPS, role_allows


def branding(request):
    caps = {}
    membership = getattr(request, "agency_membership", None)
    if membership and membership.is_active:
        role = membership.role
        for capability in ROLE_CAPS:
            caps[capability] = role_allows(role, capability)
    return {
        "PLATFORM_NAME": getattr(settings, "PLATFORM_NAME", "Rombo Voyage"),
        "PLATFORM_PRIMARY": getattr(settings, "PLATFORM_PRIMARY_COLOR", "#1D4ED7"),
        "agency_caps": caps,
    }
