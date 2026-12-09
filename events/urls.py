from django.urls import path

from . import views


app_name = "events"


urlpatterns = [
    path(
        "",
        views.home,
        name="home",
    ),

    path(
        "events/",
        views.event_list,
        name="event_list",
    ),

    path(
        "events/<int:event_id>/",
        views.event_detail,
        name="event_detail",
    ),

    path(
        "events/<int:event_id>/seats/",
        views.seat_selection,
        name="seat_selection",
    ),

    path(
        "events/<int:event_id>/review/",
        views.review_submit,
        name="review_submit",
    ),
]