from apps.agencies.models import AgencyMembership


class CurrentAgencyMiddleware:
    """Attach request.agency from the authenticated user's active membership."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.agency = None
        request.agency_membership = None
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            membership = (
                AgencyMembership.objects.select_related("agency")
                .filter(user=user, is_active=True)
                .first()
            )
            if membership:
                request.agency = membership.agency
                request.agency_membership = membership
        return self.get_response(request)