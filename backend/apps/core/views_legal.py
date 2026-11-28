from django.views.generic import TemplateView


class HelpView(TemplateView):
    template_name = "public/help.html"


class TermsView(TemplateView):
    template_name = "public/legal_terms.html"


class PrivacyView(TemplateView):
    template_name = "public/legal_privacy.html"


class CancellationPolicyView(TemplateView):
    template_name = "public/legal_cancellation.html"


class PublicTicketsLookupView(TemplateView):
    """Find a ticket without account — identity check via reference + passenger name."""

    template_name = "public/tickets_lookup.html"

    def get_context_data(self, **kwargs):
        from apps.tickets.models import Ticket

        ctx = super().get_context_data(**kwargs)
        ref = self.request.GET.get("reference", "").strip()
        name = self.request.GET.get("passenger_name", "").strip()
        ticket = None
        if ref and name:
            ticket = (
                Ticket.objects.filter(booking__reference__iexact=ref, passenger_name__iexact=name)
                .select_related("trip", "agency", "booking")
                .first()
            )
            if not ticket:
                ticket = (
                    Ticket.objects.filter(number__iexact=ref, passenger_name__iexact=name)
                    .select_related("trip", "agency", "booking")
                    .first()
                )
        ctx["ticket"] = ticket
        ctx["searched"] = bool(ref and name)
        return ctx