from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
)
from django.contrib.auth.models import User

from .models import Customer


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Имя пользователя",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите логин",
                "autocomplete": "username",
            },
        ),
    )

    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите пароль",
                "autocomplete": "current-password",
            },
        ),
    )


class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=100,
        label="Имя и фамилия",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ева Палочкина",
            },
        ),
    )

    email = forms.EmailField(
        max_length=100,
        label="Электронная почта",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "name@example.com",
            },
        ),
    )

    phone = forms.CharField(
        max_length=20,
        required=False,
        label="Номер телефона",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "+7 701 000 00 00",
            },
        ),
    )

    class Meta:
        model = User

        fields = [
            "username",
            "full_name",
            "email",
            "phone",
            "password1",
            "password2",
        ]

        labels = {
            "username": "Имя пользователя",
        }

        widgets = {
            "username": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Придумайте логин",
                    "autocomplete": "username",
                },
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["password1"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Придумайте пароль",
                "autocomplete": "new-password",
            },
        )

        self.fields["password2"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": "Повторите пароль",
                "autocomplete": "new-password",
            },
        )

    def clean_email(self):
        email = (
            self.cleaned_data["email"]
            .strip()
            .lower()
        )

        if User.objects.filter(
            email__iexact=email,
        ).exists():
            raise forms.ValidationError(
                "Пользователь с такой почтой уже существует."
            )

        if Customer.objects.filter(
            email__iexact=email,
        ).exists():
            raise forms.ValidationError(
                "Покупатель с такой почтой уже существует."
            )

        return email


class ProfileForm(forms.Form):
    full_name = forms.CharField(
        max_length=100,
        label="Имя и фамилия",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
            },
        ),
    )

    email = forms.EmailField(
        max_length=100,
        label="Электронная почта",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
            },
        ),
    )

    phone = forms.CharField(
        max_length=20,
        required=False,
        label="Номер телефона",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
            },
        ),
    )

    def __init__(
        self,
        *args,
        auth_user=None,
        customer=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self.auth_user = auth_user
        self.customer = customer

    def clean_email(self):
        email = (
            self.cleaned_data["email"]
            .strip()
            .lower()
        )

        auth_query = User.objects.filter(
            email__iexact=email,
        )

        if self.auth_user is not None:
            auth_query = auth_query.exclude(
                pk=self.auth_user.pk,
            )

        if auth_query.exists():
            raise forms.ValidationError(
                "Эта почта уже используется."
            )

        customer_query = Customer.objects.filter(
            email__iexact=email,
        )

        if self.customer is not None:
            customer_query = customer_query.exclude(
                pk=self.customer.pk,
            )

        if customer_query.exists():
            raise forms.ValidationError(
                "Эта почта уже используется покупателем."
            )

        return email