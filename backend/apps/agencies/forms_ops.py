from django import forms

from apps.destinations.models import Destination
from apps.drivers.models import Driver
from apps.fleet.models import Bus
from apps.routes.models import Route
from apps.trips.models import Trip, TripBusAssignment


class AgencyDestinationForm(forms.ModelForm):
    class Meta:
        model = Destination
        fields = ("name", "province", "country", "locality", "description", "is_active")
        widgets = {f: forms.TextInput(attrs={"class": "input"}) for f in ("name", "province", "country", "locality")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["description"].widget.attrs.update({"class": "input", "rows": 3})
        self.fields["is_active"].widget.attrs.update({"class": "input"})


class AgencyRouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = (
            "origin",
            "destination",
            "distance_km",
            "estimated_duration_minutes",
            "description",
            "is_active",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != "is_active":
                field.widget.attrs["class"] = "input"
        self.fields["origin"].queryset = Destination.objects.filter(is_active=True)
        self.fields["destination"].queryset = Destination.objects.filter(is_active=True)


class AgencyBusForm(forms.ModelForm):
    class Meta:
        model = Bus
        fields = (
            "plate_number",
            "brand",
            "model_name",
            "capacity",
            "status",
            "ownership",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"


class AgencyDriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = (
            "first_name",
            "last_name",
            "phone",
            "license_number",
            "license_category",
            "license_expiry",
            "status",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"


class AgencyTripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = (
            "route",
            "bus",
            "driver",
            "departure_date",
            "departure_time",
            "estimated_arrival_time",
            "price",
            "total_seats",
            "status",
            "conditions",
        )

    def __init__(self, *args, agency=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.agency = agency
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"
        if agency:
            self.fields["route"].queryset = Route.objects.for_agency(agency).filter(is_active=True)
            self.fields["bus"].queryset = Bus.objects.for_agency(agency)
            self.fields["driver"].queryset = Driver.objects.for_agency(agency)
            self.fields["bus"].required = False
            self.fields["driver"].required = False

    def clean(self):
        cleaned = super().clean()
        if not self.agency:
            return cleaned
        for key in ("route", "bus", "driver"):
            obj = cleaned.get(key)
            if obj and getattr(obj, "agency_id", None) not in (None, self.agency.id):
                self.add_error(key, "Ressource hors agence.")
        return cleaned


class TripBusAssignmentForm(forms.ModelForm):
    class Meta:
        model = TripBusAssignment
        fields = ("bus", "driver", "capacity", "is_primary")

    def __init__(self, *args, agency=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.agency = agency
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"
        if agency:
            self.fields["bus"].queryset = Bus.objects.for_agency(agency)
            self.fields["driver"].queryset = Driver.objects.for_agency(agency)
            self.fields["driver"].required = False
