from django.db.models import (
    Avg,
    Count,
    Max,
    Min,
    Q,
)

from .models import Event, EventSeat


def get_event_catalog():
    return (
        Event.objects
        .select_related(
            "category",
            "organizer",
            "venue",
        )
        .annotate(
            free_seats=Count(
                "event_seats",
                filter=Q(
                    event_seats__status=(
                        EventSeat.STATUS_FREE
                    ),
                ),
            ),

            min_price=Min(
                "event_seats__price",
                filter=Q(
                    event_seats__status=(
                        EventSeat.STATUS_FREE
                    ),
                ),
            ),

            max_price=Max(
                "event_seats__price",
            ),

            avg_rating=Avg(
                "reviews__rating",
            ),
        )
    )


def search_events(
    query="",
    category_id=None,
    city="",
    date_from=None,
    date_to=None,
):
    events = get_event_catalog()

    if query:
        events = events.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(organizer__name__icontains=query)
            | Q(venue__name__icontains=query)
        )

    if category_id:
        events = events.filter(
            category_id=category_id,
        )

    if city:
        events = events.filter(
            venue__city__iexact=city,
        )

    if date_from:
        events = events.filter(
            event_date__gte=date_from,
        )

    if date_to:
        events = events.filter(
            event_date__lte=date_to,
        )

    return events.order_by(
        "event_date",
        "event_time",
    )


def get_event_with_statistics(event_id):
    return (
        get_event_catalog()
        .get(event_id=event_id)
    )


def get_free_seats(event_id):
    return (
        EventSeat.objects
        .filter(
            event_id=event_id,
            status=EventSeat.STATUS_FREE,
        )
        .select_related(
            "event",
            "seat",
            "seat__venue",
        )
        .order_by(
            "seat__row_number",
            "seat__seat_number",
        )
    )