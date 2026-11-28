from django import forms
from django.contrib.auth import get_user_model
from django.utils.text import slugify

from apps.agencies.models import Agency, AgencyMembership

User = get_user_model()

INPUT = {"class": "input"}


class SuperAdminAgencyCreateForm(forms.Form):
    """Création d’une agence + compte administrateur agence (par le superadmin)."""

    name = forms.CharField(label="Nom de l’agence", max_length=200, widget=forms.TextInput(attrs=INPUT))
    city = forms.CharField(label="Ville", max_length=100, required=False, widget=forms.TextInput(attrs=INPUT))
    phone = forms.CharField(label="Téléphone agence", max_length=32, required=False, widget=forms.TextInput(attrs=INPUT))
    email = forms.EmailField(label="Email agence", required=False, widget=forms.EmailInput(attrs=INPUT))
    description = forms.CharField(
        label="Description", required=False, widget=forms.Textarea(attrs={**INPUT, "rows": 3})
    )
    owner_username = forms.CharField(label="Identifiant du responsable", max_length=150, widget=forms.TextInput(attrs=INPUT))
    owner_email = forms.EmailField(label="Email du responsable", widget=forms.EmailInput(attrs=INPUT))
    owner_first_name = forms.CharField(label="Prénom", max_length=150, widget=forms.TextInput(attrs=INPUT))
    owner_last_name = forms.CharField(label="Nom", max_length=150, widget=forms.TextInput(attrs=INPUT))
    owner_password = forms.CharField(
        label="Mot de passe temporaire",
        widget=forms.PasswordInput(attrs=INPUT),
        min_length=8,
    )

    def clean_owner_username(self):
        username = self.cleaned_data["owner_username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Cet identifiant existe déjà.")
        return username

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        base = slugify(name) or "agence"
        if Agency.objects.filter(slug=base).exists():
            raise forms.ValidationError("Une agence avec un nom similaire existe déjà.")
        return name

    def save(self):
        data = self.cleaned_data
        owner = User.objects.create_user(
            username=data["owner_username"],
            email=data["owner_email"],
            password=data["owner_password"],
            first_name=data["owner_first_name"],
            last_name=data["owner_last_name"],
            user_type=User.UserType.AGENCY_STAFF,
        )
        slug = slugify(data["name"]) or f"agence-{owner.pk}"
        agency = Agency.objects.create(
            name=data["name"],
            slug=slug,
            city=data.get("city") or "",
            phone=data.get("phone") or "",
            email=data.get("email") or data["owner_email"],
            description=data.get("description") or "",
            owner=owner,
            validation_status=Agency.ValidationStatus.APPROVED,
            is_active=True,
        )
        AgencyMembership.objects.create(
            user=owner,
            agency=agency,
            role=AgencyMembership.Role.AGENCY_ADMIN,
            is_active=True,
        )
        return agency, owner


class AgencyStaffCreateForm(forms.Form):
    """Création d’un membre du personnel par l’agence."""

    username = forms.CharField(label="Identifiant", max_length=150, widget=forms.TextInput(attrs=INPUT))
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs=INPUT))
    first_name = forms.CharField(label="Prénom", max_length=150, widget=forms.TextInput(attrs=INPUT))
    last_name = forms.CharField(label="Nom", max_length=150, widget=forms.TextInput(attrs=INPUT))
    phone = forms.CharField(label="Téléphone", max_length=32, required=False, widget=forms.TextInput(attrs=INPUT))
    password = forms.CharField(
        label="Mot de passe temporaire",
        widget=forms.PasswordInput(attrs=INPUT),
        min_length=8,
    )
    role = forms.ChoiceField(
        label="Rôle",
        choices=AgencyMembership.Role.choices,
        widget=forms.Select(attrs=INPUT),
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Cet identifiant existe déjà.")
        return username

    def save(self, *, agency):
        data = self.cleaned_data
        user = User.objects.create_user(
            username=data["username"],
            email=data["email"],
            password=data["password"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=data.get("phone") or "",
            user_type=User.UserType.AGENCY_STAFF,
        )
        membership = AgencyMembership.objects.create(
            user=user,
            agency=agency,
            role=data["role"],
            is_active=True,
        )
        return user, membership
