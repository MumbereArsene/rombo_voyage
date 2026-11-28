from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import ListView, TemplateView

from apps.cash_register.models import CashRegister
from apps.cash_register.services import close_cash_register, open_cash_register
from apps.core.mixins import AgencyQuerysetMixin, AgencyRequiredMixin


class CashRegisterView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/cash_register.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        agency = self.request.agency
        ctx["open_register"] = CashRegister.objects.filter(
            agency=agency, status=CashRegister.Status.OPEN
        ).first()
        ctx["registers"] = CashRegister.objects.for_agency(agency)[:20]
        return ctx

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        try:
            if action == "open":
                balance = Decimal(request.POST.get("opening_balance") or "0")
                open_cash_register(agency=request.agency, user=request.user, opening_balance=balance)
                messages.success(request, "Caisse ouverte.")
            elif action == "close":
                register = CashRegister.objects.get(
                    agency=request.agency, status=CashRegister.Status.OPEN
                )
                counted = Decimal(request.POST.get("counted_cash") or "0")
                close_cash_register(register=register, user=request.user, counted_cash=counted)
                messages.success(request, "Caisse clôturée.")
        except (ValueError, InvalidOperation, CashRegister.DoesNotExist) as exc:
            messages.error(request, str(exc))
        return redirect("agency:cash")


class CashHistoryView(AgencyRequiredMixin, AgencyQuerysetMixin, ListView):
    model = CashRegister
    template_name = "agency/cash_history.html"
    context_object_name = "registers"
    paginate_by = 30