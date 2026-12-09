from django.contrib import admin

from .models import (
    Category,
    Event,
    EventSeat,
    Organizer,
    Review,
    Seat,
    Venue,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "category_id",
        "name",
    )

    search_fields = (
        "name",
    )


@admin.register(Organizer)
class OrganizerAdmin(admin.ModelAdmin):
    list_display = (
        "organizer_id",
        "name",
        "email",
        "phone",
    )

    search_fields = (
        "name",
        "email",
    )


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = (
        "venue_id",
        "name",
        "city",
        "capacity",
    )

    list_filter = (
        "city",
    )

    search_fields = (
        "name",
        "address",
        "city",
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "event_id",
        "title",
        "event_date",
        "event_time",
        "category",
        "venue",
    )

    list_filter = (
        "category",
        "venue__city",
        "event_date",
    )

    search_fields = (
        "title",
        "description",
        "organizer__name",
        "venue__name",
    )

    list_select_related = (
        "category",
        "organizer",
        "venue",
    )

    ordering = (
        "event_date",
        "event_time",
    )


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = (
        "seat_id",
        "venue",
        "row_number",
        "seat_number",
        "seat_category",
    )

    list_filter = (
        "venue",
        "seat_category",
    )

    search_fields = (
        "row_number",
        "seat_number",
        "venue__name",
    )

    list_select_related = (
        "venue",
    )


@admin.register(EventSeat)
class EventSeatAdmin(admin.ModelAdmin):
    list_display = (
        "event_seat_id",
        "event",
        "seat",
        "price",
        "status",
    )

    list_filter = (
        "status",
        "event",
        "seat__seat_category",
    )

    search_fields = (
        "event__title",
        "seat__row_number",
        "seat__seat_number",
    )

    list_select_related = (
        "event",
        "seat",
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "review_id",
        "event",
        "customer",
        "rating",
        "review_date",
    )

    list_filter = (
        "rating",
        "review_date",
    )

    search_fields = (
        "event__title",
        "customer__full_name",
        "comment",
    )

    list_select_related = (
        "event",
        "customer",
    )