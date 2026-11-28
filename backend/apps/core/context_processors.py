from django.conf import settings


def branding(request):
    return {
        "PLATFORM_NAME": getattr(settings, "PLATFORM_NAME", "Rombo Voyage"),
        "PLATFORM_PRIMARY": getattr(settings, "PLATFORM_PRIMARY_COLOR", "#1D4ED7"),
    }