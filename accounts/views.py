from django.contrib import messages
from django.contrib.auth import (
    login,
    logout,
)
from django.contrib.auth.decorators import (
    login_required,
)
from django.contrib.auth.views import (
    redirect_to_login,
)
from django.shortcuts import (
    redirect,
    render,
)
from django.urls import reverse

from .forms import (
    LoginForm,
    ProfileForm,
    RegistrationForm,
)
from .services import (
    create_customer_account,
    get_customer_for_auth_user,
    update_customer_account,
)


def login_view(request):
    if request.user.is_authenticated:
        return redirect("events:home")

    next_url = request.GET.get(
        "next",
        request.POST.get("next", ""),
    )

    form = LoginForm(
        request=request,
        data=(
            request.POST
            if request.method == "POST"
            else None
        ),
    )

    if request.method == "POST" and form.is_valid():
        login(
            request,
            form.get_user(),
        )

        messages.success(
            request,
            "Вы успешно вошли.",
        )

        if next_url.startswith("/"):
            return redirect(next_url)

        return redirect("events:home")

    return render(
        request,
        "accounts/login.html",
        {
            "form": form,
            "next": next_url,
        },
    )


def register_view(request):
    if request.user.is_authenticated:
        return redirect("events:home")

    form = RegistrationForm(
        request.POST or None,
    )

    if request.method == "POST" and form.is_valid():
        auth_user, customer = (
            create_customer_account(
                form=form,
            )
        )

        login(
            request,
            auth_user,
        )

        messages.success(
            request,
            (
                "Аккаунт создан. "
                "Добро пожаловать в NIGHTPASS!"
            ),
        )

        return redirect(
            "accounts:profile",
        )

    return render(
        request,
        "accounts/register.html",
        {
            "form": form,
        },
    )


def logout_view(request):
    if request.method == "POST":
        logout(request)

        messages.success(
            request,
            "Вы вышли из аккаунта.",
        )

    return redirect("events:home")


@login_required
def profile_view(request):
    customer = get_customer_for_auth_user(
        request.user,
    )

    return render(
        request,
        "accounts/profile.html",
        {
            "customer": customer,
        },
    )


@login_required
def profile_edit_view(request):
    customer = get_customer_for_auth_user(
        request.user,
    )

    if customer is None:
        messages.error(
            request,
            (
                "Профиль покупателя не найден. "
                "Укажите почту через администратора."
            ),
        )

        return redirect(
            "accounts:profile",
        )

    initial = {
        "full_name": customer.full_name,
        "email": customer.email,
        "phone": customer.phone or "",
    }

    form = ProfileForm(
        request.POST or None,
        initial=initial,
        auth_user=request.user,
        customer=customer,
    )

    if request.method == "POST" and form.is_valid():
        update_customer_account(
            auth_user=request.user,
            customer=customer,
            cleaned_data=form.cleaned_data,
        )

        messages.success(
            request,
            "Профиль обновлён.",
        )

        return redirect(
            "accounts:profile",
        )

    return render(
        request,
        "accounts/profile_edit.html",
        {
            "form": form,
            "customer": customer,
        },
    )