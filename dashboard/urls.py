from django.urls import path

from . import views


app_name = "dashboard"


urlpatterns = [
    path(
        "",
        views.index,
        name="index",
    ),

    path(
        "events/",
        views.event_list,
        name="event_list",
    ),

    path(
        "events/create/",
        views.event_create,
        name="event_create",
    ),

    path(
        "events/<int:event_id>/edit/",
        views.event_update,
        name="event_update",
    ),

    path(
        "events/<int:event_id>/delete/",
        views.event_delete,
        name="event_delete",
    ),

    path(
        "orders/",
        views.order_list,
        name="order_list",
    ),

    path(
        "orders/<int:order_id>/",
        views.order_detail,
        name="order_detail",
    ),

    path(
        "orders/<int:order_id>/cancel/",
        views.order_cancel,
        name="order_cancel",
    ),

    path(
        "users/",
        views.user_list,
        name="user_list",
    ),

    path(
        "reviews/",
        views.review_list,
        name="review_list",
    ),

    path(
        "reviews/<int:review_id>/delete/",
        views.review_delete,
        name="review_delete",
    ),

    path(
        "statistics/",
        views.statistics,
        name="statistics",
    ),
]