from django.contrib import admin

from .models import (
    Order,
    Payment,
    Ticket,
)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_id",
        "customer",
        "order_date",
        "total_amount",
        "status",
    )

    list_filter = (
        "status",
        "order_date",
    )

    search_fields = (
        "customer__full_name",
        "customer__email",
    )

    list_select_related = (
        "customer",
    )

    ordering = (
        "-order_date",
    )


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "ticket_id",
        "order",
        "event_name",
        "seat_name",
        "status",
    )

    list_filter = (
        "status",
        "event_seat__event",
    )

    search_fields = (
        "event_seat__event__title",
        "order__customer__full_name",
    )

    list_select_related = (
        "order",
        "event_seat",
        "event_seat__event",
        "event_seat__seat",
    )

    @admin.display(
        description="Мероприятие",
    )
    def event_name(self, ticket):
        return ticket.event.title

    @admin.display(
        description="Место",
    )
    def seat_name(self, ticket):
        return (
            f"Ряд {ticket.seat.row_number}, "
            f"место {ticket.seat.seat_number}"
        )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "payment_id",
        "order",
        "amount",
        "method",
        "status",
        "payment_date",
    )

    list_filter = (
        "method",
        "status",
        "payment_date",
    )

    search_fields = (
        "order__customer__full_name",
        "order__customer__email",
    )

    list_select_related = (
        "order",
        "order__customer",
    )