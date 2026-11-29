from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from apps.accounts.forms import AdminLoginForm, LoginForm, RegisterForm
from apps.core.mixins import TravelerRequiredMixin


def _safe_backdrop_path(raw: str) -> str:
    """Relative path only — used as blurred iframe behind auth modal."""
    path = (raw or "/").strip() or "/"
    if not path.startswith("/") or path.startswith("//"):
        return "/?auth_backdrop=1"
    if path.startswith("/accounts/login") or path.startswith("/accounts/register"):
        return "/?auth_backdrop=1"
    sep = "&" if "?" in path else "?"
    return f"{path}{sep}auth_backdrop=1"


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        nxt = self.request.GET.get("next") or self.request.POST.get("next") or ""
        ctx["next"] = nxt
        ctx["backdrop_src"] = _safe_backdrop_path(nxt or "/")
        return ctx


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("traveler:dashboard")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        nxt = self.request.GET.get("next") or ""
        ctx["backdrop_src"] = _safe_backdrop_path(nxt or "/")
        return ctx

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Compte créé avec succès.")
        return response


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("public:home")
    http_method_names = ["get", "post", "options"]

    def get(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)


class AdminLoginView(LoginView):
    template_name = "superadmin/login.html"
    authentication_form = AdminLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse_lazy("superadmin:dashboard")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if getattr(request.user, "is_platform_admin", False) or request.user.is_superuser:
                return redirect("superadmin:dashboard")
            return redirect("public:home")
        return super().dispatch(request, *args, **kwargs)


class AdminLogoutView(LogoutView):
    next_page = reverse_lazy("superadmin:login")
    http_method_names = ["get", "post", "options"]

    def get(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)


class PostLoginRedirectView(TemplateView):
    def get(self, request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect("accounts:login")
        if user.is_platform_admin:
            return redirect("superadmin:dashboard")
        if getattr(request, "agency", None):
            return redirect("agency:dashboard")
        return redirect("traveler:dashboard")


class TravelerDashboardView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/dashboard.html"


class TravelerProfileView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/profile.html"


class TravelerTicketsView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/tickets.html"


class TravelerBookingsView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/bookings.html"