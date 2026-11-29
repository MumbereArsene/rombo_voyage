from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from apps.agencies.forms_ops import (
    AgencyBusForm,
    AgencyDestinationForm,
    AgencyDriverForm,
    AgencyRouteForm,
    AgencyTripForm,
    TripBusAssignmentForm,
)
from apps.core.mixins import AgencyRoleRequiredMixin
from apps.destinations.models import Destination
from apps.drivers.models import Driver
from apps.fleet.models import Bus
from apps.routes.models import Route
from apps.seats.services import generate_seats_for_trip
from apps.trips.models import Trip, TripBusAssignment


class AgencyDestinationCreateView(AgencyRoleRequiredMixin, CreateView):
    model = Destination
    form_class = AgencyDestinationForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:destinations")
    required_capability = "destinations"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Nouvelle destination"
        return ctx

    def form_valid(self, form):
        messages.success(self.request, "Destination créée (référentiel partagé).")
        return super().form_valid(form)


class AgencyRouteCreateView(AgencyRoleRequiredMixin, CreateView):
    model = Route
    form_class = AgencyRouteForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:routes")
    required_capability = "routes"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Nouveau trajet"
        return ctx

    def form_valid(self, form):
        form.instance.agency = self.request.agency
        messages.success(self.request, "Trajet créé.")
        return super().form_valid(form)


class AgencyRouteUpdateView(AgencyRoleRequiredMixin, UpdateView):
    model = Route
    form_class = AgencyRouteForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:routes")
    required_capability = "routes"

    def get_queryset(self):
        return Route.objects.for_agency(self.request.agency)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Modifier le trajet"
        return ctx


class AgencyBusCreateView(AgencyRoleRequiredMixin, CreateView):
    model = Bus
    form_class = AgencyBusForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:fleet")
    required_capability = "fleet"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Ajouter un bus"
        return ctx

    def form_valid(self, form):
        form.instance.agency = self.request.agency
        messages.success(self.request, "Bus ajouté.")
        return super().form_valid(form)


class AgencyBusUpdateView(AgencyRoleRequiredMixin, UpdateView):
    model = Bus
    form_class = AgencyBusForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:fleet")
    required_capability = "fleet"

    def get_queryset(self):
        return Bus.objects.for_agency(self.request.agency)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Modifier le bus"
        return ctx


class AgencyDriverCreateView(AgencyRoleRequiredMixin, CreateView):
    model = Driver
    form_class = AgencyDriverForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:drivers")
    required_capability = "drivers"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Ajouter un chauffeur"
        return ctx

    def form_valid(self, form):
        form.instance.agency = self.request.agency
        messages.success(self.request, "Chauffeur ajouté.")
        return super().form_valid(form)


class AgencyTripCreateView(AgencyRoleRequiredMixin, CreateView):
    model = Trip
    form_class = AgencyTripForm
    template_name = "agency/form.html"
    success_url = reverse_lazy("agency:trips")
    required_capability = "trips"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["agency"] = self.request.agency
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Programmer un voyage"
        return ctx

    def form_valid(self, form):
        form.instance.agency = self.request.agency
        if form.instance.available_seats is None:
            form.instance.available_seats = form.instance.total_seats
        response = super().form_valid(form)
        trip = self.object
        if trip.bus_id:
            TripBusAssignment.objects.get_or_create(
                trip=trip,
                bus=trip.bus,
                defaults={
                    "agency": trip.agency,
                    "driver": trip.driver,
                    "capacity": trip.bus.capacity,
                    "is_primary": True,
                },
            )
            if not trip.seats.exists():
                generate_seats_for_trip(trip)
            trip.refresh_capacity_from_assignments()
        messages.success(self.request, "Voyage programmé.")
        return response


class AgencyTripAssignmentCreateView(AgencyRoleRequiredMixin, CreateView):
    model = TripBusAssignment
    form_class = TripBusAssignmentForm
    template_name = "agency/form.html"
    required_capability = "trips"

    def dispatch(self, request, *args, **kwargs):
        self.trip = get_object_or_404(Trip, pk=kwargs["trip_id"], agency=request.agency)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["agency"] = self.request.agency
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = f"Affecter un bus — {self.trip}"
        return ctx

    def form_valid(self, form):
        form.instance.agency = self.request.agency
        form.instance.trip = self.trip
        if not form.instance.capacity:
            form.instance.capacity = form.cleaned_data["bus"].capacity
        response = super().form_valid(form)
        # Generate seats for this bus on the trip if primary/first
        if self.trip.bus_id is None:
            self.trip.bus = form.instance.bus
            self.trip.driver = form.instance.driver
            self.trip.save(update_fields=["bus", "driver", "updated_at"])
            generate_seats_for_trip(self.trip)
        self.trip.refresh_capacity_from_assignments()
        messages.success(self.request, "Bus affecté au départ.")
        return response

    def get_success_url(self):
        return reverse_lazy("agency:trips")
