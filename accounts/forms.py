from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300"}))
    name = forms.CharField(widget=forms.TextInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300"}))
    phone = forms.CharField(required=False, widget=forms.TextInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300"}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300"}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300"}))

    class Meta:
        model = User
        fields = ("email", "name", "phone", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_customer = True
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(widget=forms.EmailInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300", "placeholder": "Email"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300", "placeholder": "Contraseña"}))
