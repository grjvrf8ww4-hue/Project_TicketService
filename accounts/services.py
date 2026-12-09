from datetime import date

from django.contrib.auth.models import Group
from django.db import transaction

from .models import Customer


def get_customer_for_auth_user(auth_user):
    if not auth_user.is_authenticated:
        return None

    if not auth_user.email:
        return None

    return Customer.objects.filter(
        email__iexact=auth_user.email,
    ).first()


@transaction.atomic
def create_customer_account(
    *,
    form,
):
    auth_user = form.save(
        commit=False,
    )

    auth_user.email = form.cleaned_data["email"]

    full_name = (
        form.cleaned_data["full_name"]
        .strip()
    )

    name_parts = full_name.split(
        maxsplit=1,
    )

    auth_user.first_name = name_parts[0]

    if len(name_parts) > 1:
        auth_user.last_name = name_parts[1]

    auth_user.save()

    reader_group = Group.objects.filter(
        name__iexact="Reader",
    ).first()

    if reader_group is not None:
        auth_user.groups.add(
            reader_group,
        )

    customer = Customer.objects.create(
        email=auth_user.email,
        full_name=full_name,
        phone=(
            form.cleaned_data.get("phone")
            or None
        ),
        registration_date=date.today(),
    )

    return auth_user, customer


@transaction.atomic
def update_customer_account(
    *,
    auth_user,
    customer,
    cleaned_data,
):
    full_name = (
        cleaned_data["full_name"]
        .strip()
    )

    email = (
        cleaned_data["email"]
        .strip()
        .lower()
    )

    phone = (
        cleaned_data.get("phone")
        or None
    )

    name_parts = full_name.split(
        maxsplit=1,
    )

    auth_user.first_name = name_parts[0]

    auth_user.last_name = (
        name_parts[1]
        if len(name_parts) > 1
        else ""
    )

    auth_user.email = email

    auth_user.save(
        update_fields=[
            "first_name",
            "last_name",
            "email",
        ],
    )

    customer.full_name = full_name
    customer.email = email
    customer.phone = phone

    customer.save(
        update_fields=[
            "full_name",
            "email",
            "phone",
        ],
    )

    return customer