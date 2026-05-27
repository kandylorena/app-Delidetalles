from django.views.generic import CreateView, TemplateView
from django.contrib.auth.views import LoginView as AuthLoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from .forms import UserRegistrationForm, UserLoginForm
from .models import User


class RegisterView(CreateView):
    model = User
    form_class = UserRegistrationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:login")


@method_decorator(ratelimit(key="ip", rate="5/m", method="POST"), name="dispatch")
class LoginView(AuthLoginView):
    form_class = UserLoginForm
    template_name = "accounts/login.html"


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/profile.html"
