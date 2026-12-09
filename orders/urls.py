from django.urls import path

from . import views


app_name = "orders"


urlpatterns = [
    path(
        "",
        views.order_list,
        name="order_list",
    ),

    path(
        "checkout/",
        views.checkout,
        name="checkout",
    ),

    path(
        "success/<int:order_id>/",
        views.success,
        name="success",
    ),

    path(
        "tickets/",
        views.ticket_list,
        name="ticket_list",
    ),

    path(
        "tickets/<int:ticket_id>/",
        views.ticket_detail,
        name="ticket_detail",
    ),

    path(
        "<int:order_id>/",
        views.order_detail,
        name="order_detail",
    ),

    path(
        "<int:order_id>/cancel/",
        views.order_cancel,
        name="order_cancel",
    ),
]