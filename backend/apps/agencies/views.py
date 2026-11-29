from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DetailView, FormView, ListView, TemplateView

from apps.agencies.forms import AgencyStaffCreateForm, SuperAdminAgencyCreateForm
from apps.agencies.models import Agency, AgencyMembership
from apps.core.mixins import AgencyRequiredMixin, SuperAdminRequiredMixin


class AgencyDashboardView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/dashboard.html"

    def get_context_data(self, **kwargs):
        from apps.bookings.models import Booking
        from apps.finance.services import agency_revenue_summary
        from apps.trips.models import Trip

        ctx = super().get_context_data(**kwargs)
        agency = self.request.agency
        ctx["trip_count"] = Trip.objects.for_agency(agency).count()
        ctx["booking_count"] = Booking.objects.for_agency(agency).count()
        ctx["summary"] = agency_revenue_summary(agency)
        return ctx


class AgencySettingsView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/settings.html"


class AgencyStaffListView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/staff.html"

    def dispatch(self, request, *args, **kwargs):
        membership = getattr(request, "agency_membership", None)
        if not membership or membership.role != AgencyMembership.Role.AGENCY_ADMIN:
            raise PermissionDenied("Seul l’administrateur de l’agence peut gérer le personnel.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["staff"] = (
            AgencyMembership.objects.filter(agency=self.request.agency)
            .select_related("user")
            .order_by("role", "user__username")
        )
        ctx["form"] = AgencyStaffCreateForm()
        return ctx


class AgencyStaffCreateView(AgencyRequiredMixin, FormView):
    template_name = "agency/staff.html"
    form_class = AgencyStaffCreateForm
    success_url = reverse_lazy("agency:staff")

    def dispatch(self, request, *args, **kwargs):
        membership = getattr(request, "agency_membership", None)
        if not membership or membership.role != AgencyMembership.Role.AGENCY_ADMIN:
            raise PermissionDenied("Seul l’administrateur de l’agence peut créer du personnel.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["staff"] = (
            AgencyMembership.objects.filter(agency=self.request.agency)
            .select_related("user")
            .order_by("role", "user__username")
        )
        return ctx

    def form_valid(self, form):
        user, membership = form.save(agency=self.request.agency)
        messages.success(
            self.request,
            f"Compte {user.username} créé ({membership.get_role_display()}).",
        )
        return super().form_valid(form)


class AgencyPartnershipsView(AgencyRequiredMixin, TemplateView):
    template_name = "agency/partnerships.html"

    def get_context_data(self, **kwargs):
        from apps.partnerships.models import Partnership
        from django.db.models import Q

        ctx = super().get_context_data(**kwargs)
        agency = self.request.agency
        ctx["partnerships"] = Partnership.objects.filter(
            Q(agency=agency) | Q(partner_agency=agency)
        ).select_related("agency", "partner_agency")
        return ctx


class PublicAgencyListView(ListView):
    model = Agency
    template_name = "public/agencies.html"
    context_object_name = "agencies"

    def get_queryset(self):
        return Agency.objects.filter(
            is_active=True,
            validation_status=Agency.ValidationStatus.APPROVED,
        )


class PublicAgencyDetailView(DetailView):
    model = Agency
    template_name = "public/agency_detail.html"
    context_object_name = "agency"
    slug_field = "slug"

    def get_queryset(self):
        return Agency.objects.filter(
            is_active=True,
            validation_status=Agency.ValidationStatus.APPROVED,
        )

    def get_context_data(self, **kwargs):
        from collections import OrderedDict

        from django.utils import timezone

        from apps.reviews.models import Review
        from apps.reviews.services import agency_rating_stats
        from apps.trips.models import Trip

        ctx = super().get_context_data(**kwargs)
        agency = self.object
        today = timezone.localdate()
        selected = self.request.GET.get("date") or ""

        trips_qs = (
            Trip.objects.filter(
                agency=agency,
                departure_date__gte=today,
                status__in=[
                    Trip.Status.OPEN,
                    Trip.Status.SCHEDULED,
                    Trip.Status.FULL,
                ],
            )
            .select_related("route", "route__origin", "route__destination", "bus")
            .order_by("departure_date", "departure_time")
        )

        # Dates disponibles (30 prochains jours avec au moins un départ)
        date_counts = OrderedDict()
        for t in trips_qs:
            date_counts[t.departure_date] = date_counts.get(t.departure_date, 0) + 1

        if selected:
            try:
                from datetime import date as date_cls

                selected_date = date_cls.fromisoformat(selected)
            except ValueError:
                selected_date = None
        else:
            selected_date = next(iter(date_counts), None)

        if selected_date:
            trips = [t for t in trips_qs if t.departure_date == selected_date]
        else:
            trips = list(trips_qs[:30])

        # Grouper tous les voyages par date pour la vue « toutes dates »
        trips_by_date = OrderedDict()
        for t in trips_qs[:80]:
            trips_by_date.setdefault(t.departure_date, []).append(t)

        ctx["stats"] = agency_rating_stats(agency)
        ctx["reviews"] = Review.objects.filter(
            agency=agency, status=Review.Status.PUBLISHED
        ).select_related("traveler")[:20]
        ctx["date_counts"] = date_counts
        ctx["selected_date"] = selected_date
        ctx["trips"] = trips
        ctx["trips_by_date"] = trips_by_date
        ctx["show_all_dates"] = self.request.GET.get("all") == "1"
        return ctx


class SuperAdminDashboardView(SuperAdminRequiredMixin, TemplateView):
    template_name = "superadmin/dashboard.html"

    def get_context_data(self, **kwargs):
        from apps.reports.services import platform_stats

        ctx = super().get_context_data(**kwargs)
        ctx["stats"] = platform_stats()
        return ctx


class SuperAdminAgencyListView(SuperAdminRequiredMixin, ListView):
    model = Agency
    template_name = "superadmin/agencies.html"
    context_object_name = "agencies"
    paginate_by = 25

    def get_queryset(self):
        return Agency.objects.select_related("owner").order_by("name")


class SuperAdminAgencyCreateView(SuperAdminRequiredMixin, FormView):
    template_name = "superadmin/agency_create.html"
    form_class = SuperAdminAgencyCreateForm
    success_url = reverse_lazy("superadmin:agencies")

    def form_valid(self, form):
        agency, owner = form.save()
        messages.success(
            self.request,
            f"Agence « {agency.name} » créée. Compte responsable : {owner.username}.",
        )
        return super().form_valid(form)


class SuperAdminAgencyUpdateView(SuperAdminRequiredMixin, FormView):
    template_name = "superadmin/agency_edit.html"
    success_url = reverse_lazy("superadmin:agencies")

    def dispatch(self, request, *args, **kwargs):
        self.agency = Agency.objects.get(pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_form_class(self):
        from django import forms

        class AgencyEditForm(forms.ModelForm):
            class Meta:
                model = Agency
                fields = (
                    "name",
                    "phone",
                    "email",
                    "city",
                    "address",
                    "description",
                    "validation_status",
                    "is_active",
                )

            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                for f in self.fields.values():
                    f.widget.attrs["class"] = "input"

        return AgencyEditForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = self.agency
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["agency"] = self.agency
        return ctx

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Agence mise à jour.")
        return super().form_valid(form)


class SuperAdminAgencyStatusView(SuperAdminRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        agency = Agency.objects.get(pk=pk)
        action = request.POST.get("action")
        if action == "approve":
            agency.validation_status = Agency.ValidationStatus.APPROVED
            agency.is_active = True
        elif action == "suspend":
            agency.validation_status = Agency.ValidationStatus.SUSPENDED
            agency.is_active = False
        elif action == "reject":
            agency.validation_status = Agency.ValidationStatus.REJECTED
            agency.is_active = False
        agency.save(update_fields=["validation_status", "is_active", "updated_at"])
        messages.success(request, f"Agence {agency.name} : {agency.get_validation_status_display()}.")
        return redirect("superadmin:agencies")
