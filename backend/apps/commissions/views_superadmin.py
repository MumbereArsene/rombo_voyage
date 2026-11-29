from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, TemplateView, View

from apps.agencies.models import Agency
from apps.commissions.models import CommissionEntry, CommissionRule, CommissionSettlement
from apps.commissions.services import agency_commission_balance, record_settlement
from apps.core.mixins import SuperAdminRequiredMixin


class SuperAdminCommissionsView(SuperAdminRequiredMixin, TemplateView):
    template_name = "superadmin/commissions.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        agencies = Agency.objects.all().order_by("name")
        rows = []
        for agency in agencies:
            bal = agency_commission_balance(agency)
            if bal["due"] or bal["settled"]:
                rows.append({"agency": agency, **bal})
        ctx["rows"] = rows
        ctx["entries"] = CommissionEntry.objects.select_related("agency", "booking").order_by("-created_at")[:100]
        ctx["rules"] = CommissionRule.objects.select_related("agency").order_by("priority")
        return ctx


class SuperAdminCommissionRuleCreateView(SuperAdminRequiredMixin, CreateView):
    model = CommissionRule
    fields = (
        "name",
        "scope",
        "agency",
        "channel",
        "mode",
        "fixed_amount",
        "percent",
        "priority",
        "is_active",
    )
    template_name = "superadmin/commission_rule_form.html"
    success_url = reverse_lazy("superadmin:commissions")

    def form_valid(self, form):
        messages.success(self.request, "Règle de commission créée.")
        return super().form_valid(form)


class SuperAdminSettlementCreateView(SuperAdminRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        agency = get_object_or_404(Agency, pk=request.POST.get("agency_id"))
        try:
            amount = Decimal(request.POST.get("amount", "0"))
        except InvalidOperation:
            messages.error(request, "Montant invalide.")
            return redirect("superadmin:commissions")
        if amount <= 0:
            messages.error(request, "Montant doit être positif.")
            return redirect("superadmin:commissions")
        settlement = record_settlement(
            agency=agency,
            amount=amount,
            recorded_by=request.user,
            notes=request.POST.get("notes", ""),
        )
        messages.success(request, f"Règlement {settlement.reference} enregistré.")
        return redirect("superadmin:commissions")


class SuperAdminSettlementsListView(SuperAdminRequiredMixin, ListView):
    model = CommissionSettlement
    template_name = "superadmin/settlements.html"
    context_object_name = "settlements"
    paginate_by = 50

    def get_queryset(self):
        return CommissionSettlement.objects.select_related("agency", "recorded_by").order_by("-created_at")
