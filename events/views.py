from datetime import date
from collections import defaultdict

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Q
from django.http import Http404
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from accounts.services import get_customer_for_auth_user

from .forms import EventFilterForm, ReviewForm
from .models import Category, Event, Review
from .services import (
    get_event_catalog,
    get_event_with_statistics,
    get_free_seats,
    search_events,
)


def home(request):
    today = date.today()
    upcoming_events = (
        get_event_catalog()
        .filter(
            event_date__gte=today,
        )
        .order_by(
            "event_date",
            "event_time",
        )
    )

    featured_events = upcoming_events[:6]

    categories = (
        Category.objects
        .all()
        .order_by("name")
    )

    context = {
        "featured_events": featured_events,
        "categories": categories,
        "events_count": upcoming_events.count(),
    }

    return render(
        request,
        "events/home.html",
        context,
    )


def event_list(request):
    form = EventFilterForm(
        request.GET or None,
    )

    events = get_event_catalog()

    if form.is_valid():
        events = search_events(
            query=form.cleaned_data.get(
                "query",
                "",
            ),
            category_id=(
                form.cleaned_data["category"].pk
                if form.cleaned_data.get("category")
                else None
            ),
            city=form.cleaned_data.get(
                "city",
                "",
            ),
            date_from=form.cleaned_data.get(
                "date_from",
            ),
            date_to=form.cleaned_data.get(
                "date_to",
            ),
        )

    sort = request.GET.get(
        "sort",
        "date",
    )

    if sort == "price":
        events = events.order_by(
            "min_price",
            "event_date",
        )

    elif sort == "rating":
        events = events.order_by(
            "-avg_rating",
            "event_date",
        )

    else:
        events = events.order_by(
            "event_date",
            "event_time",
        )

    paginator = Paginator(
        events,
        9,
    )

    page = paginator.get_page(
        request.GET.get("page"),
    )

    query_parameters = request.GET.copy()

    query_parameters.pop(
        "page",
        None,
    )

    context = {
        "form": form,
        "page": page,
        "events": page.object_list,
        "sort": sort,
        "query_string": (
            query_parameters.urlencode()
        ),
    }

    return render(
        request,
        "events/event_list.html",
        context,
    )


def event_detail(request, event_id):
    event = get_object_or_404(
        get_event_catalog(),
        event_id=event_id,
    )

    reviews = (
        Review.objects
        .filter(event=event)
        .select_related("customer")
        .order_by("-review_date")
    )

    similar_events = (
        get_event_catalog()
        .filter(
            category=event.category,
        )
        .exclude(
            event_id=event.event_id,
        )
        .order_by(
            "event_date",
        )[:3]
    )

    user_review = None
    customer = get_customer_for_auth_user(
        request.user,
    )

    if customer is not None:
        user_review = reviews.filter(
            customer=customer,
        ).first()

    context = {
        "event": event,
        "reviews": reviews,
        "similar_events": similar_events,
        "review_form": ReviewForm(
            instance=user_review,
        ),
        "user_review": user_review,
    }

    return render(
        request,
        "events/event_detail.html",
        context,
    )


def seat_selection(request, event_id):
    event = get_object_or_404(
        get_event_catalog(),
        event_id=event_id,
    )

    free_seats = get_free_seats(
        event_id=event.event_id,
    )

    rows = defaultdict(list)

    for event_seat in free_seats:
        rows[event_seat.seat.row_number].append(
            event_seat,
        )

    sorted_rows = sorted(
        rows.items(),
        key=lambda item: (
            str(item[0]).zfill(10)
        ),
    )

    context = {
        "event": event,
        "seat_rows": sorted_rows,
        "free_seats_count": free_seats.count(),
    }

    return render(
        request,
        "events/seat_selection.html",
        context,
    )


@login_required
def review_submit(request, event_id):
    if request.method != "POST":
        raise Http404

    event = get_object_or_404(
        Event,
        event_id=event_id,
    )

    customer = get_customer_for_auth_user(
        request.user,
    )

    if customer is None:
        messages.error(
            request,
            (
                "Профиль покупателя не найден. "
                "Проверьте электронную почту."
            ),
        )

        return redirect(
            "events:event_detail",
            event_id=event.event_id,
        )

    existing_review = (
        Review.objects
        .filter(
            customer=customer,
            event=event,
        )
        .first()
    )

    form = ReviewForm(
        request.POST,
        instance=existing_review,
    )

    if not form.is_valid():
        messages.error(
            request,
            "Проверьте данные отзыва.",
        )

        return redirect(
            "events:event_detail",
            event_id=event.event_id,
        )

    review = form.save(
        commit=False,
    )

    review.customer = customer
    review.event = event
    review.review_date = date.today()

    try:
        review.save()

    except IntegrityError:
        messages.error(
            request,
            (
                "Вы уже оставляли отзыв "
                "на это мероприятие."
            ),
        )

    else:
        messages.success(
            request,
            "Отзыв сохранён.",
        )

    return redirect(
        "events:event_detail",
        event_id=event.event_id,
    )