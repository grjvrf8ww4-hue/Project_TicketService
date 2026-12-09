from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "user_id",
        "full_name",
        "email",
        "phone",
        "registration_date",
    )

    search_fields = (
        "full_name",
        "email",
        "phone",
    )

    list_filter = (
        "registration_date",
    )

    ordering = (
        "full_name",
    )