from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from apps.accounts.models import User


class LoginForm(AuthenticationForm):
    """Connexion publique : voyageurs et personnel d’agence uniquement."""

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "input",
                "placeholder": "Nom d'utilisateur ou email",
                "autocomplete": "username",
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "input",
                "placeholder": "Mot de passe",
                "autocomplete": "current-password",
            }
        )
    )

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if getattr(user, "is_platform_admin", False) or user.is_superuser:
            raise forms.ValidationError(
                "Les administrateurs se connectent via l’espace administration.",
                code="admin_portal_only",
            )


class AdminLoginForm(AuthenticationForm):
    """Connexion réservée aux administrateurs plateforme."""

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "input",
                "placeholder": "Identifiant admin",
                "autocomplete": "username",
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "input",
                "placeholder": "Mot de passe",
                "autocomplete": "current-password",
            }
        )
    )

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not (getattr(user, "is_platform_admin", False) or user.is_superuser):
            raise forms.ValidationError(
                "Accès réservé aux administrateurs de la plateforme.",
                code="not_platform_admin",
            )


class RegisterForm(UserCreationForm):
    """Inscription publique réservée aux clients / voyageurs."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "input", "placeholder": "Email"}),
    )
    first_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={"class": "input", "placeholder": "Prénom"}),
    )
    last_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={"class": "input", "placeholder": "Nom"}),
    )
    phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "input", "placeholder": "Téléphone"}),
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "phone", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"class": "input", "placeholder": "Identifiant"})
        self.fields["password1"].widget.attrs.update({"class": "input", "placeholder": "Mot de passe"})
        self.fields["password2"].widget.attrs.update(
            {"class": "input", "placeholder": "Confirmer le mot de passe"}
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = User.UserType.TRAVELER
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user