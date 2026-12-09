from django.contrib import messages
from django.contrib.auth.decorators import (
    user_passes_test,
)
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import IntegrityError, connection
from django.db.models import (
    Count,
    Q,
    Sum,
)
from django.http import Http404
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from accounts.models import Customer
from events.models import (
    Event,
    EventSeat,
    Review,
)
from events.services import get_event_catalog
from orders.models import (
    Order,
    Payment,
    Ticket,
)
from orders.services import (
    PurchaseError,
    cancel_order,
    get_order_with_details,
)

from .forms import EventForm


def is_dashboard_user(user):
    if not user.is_authenticated:
        return False

    if user.is_superuser or user.is_staff:
        return True

    return user.groups.filter(
        name__in=[
            "Operator",
            "Admin",
        ],
    ).exists()


dashboard_required = user_passes_test(
    is_dashboard_user,
    login_url="accounts:login",
)


def _paginate(request, queryset, per_page=20):
    paginator = Paginator(
        queryset,
        per_page,
    )

    return paginator.get_page(
        request.GET.get("page"),
    )


def _cursor_rows(cursor):
    columns = [
        column[0]
        for column in cursor.description
    ]

    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]


@dashboard_required
def index(request):
    statistics = {
        "events": Event.objects.count(),

        "customers": Customer.objects.count(),

        "orders": Order.objects.count(),

        "tickets": Ticket.objects.filter(
            status=Ticket.STATUS_PAID,
        ).count(),

        "revenue": (
            Payment.objects
            .filter(
                status=Payment.STATUS_SUCCESS,
            )
            .aggregate(
                total=Sum("amount"),
            )["total"]
            or 0
        ),

        "free_seats": EventSeat.objects.filter(
            status=EventSeat.STATUS_FREE,
        ).count(),
    }

    recent_orders = (
        Order.objects
        .select_related("customer")
        .order_by("-order_date")[:8]
    )

    upcoming_events = (
        get_event_catalog()
        .order_by(
            "event_date",
            "event_time",
        )[:6]
    )

    return render(
        request,
        "dashboard/index.html",
        {
            "statistics": statistics,
            "recent_orders": recent_orders,
            "upcoming_events": upcoming_events,
        },
    )


@dashboard_required
def event_list(request):
    query = request.GET.get(
        "query",
        "",
    ).strip()

    events = (
        get_event_catalog()
        .order_by(
            "-event_date",
            "event_time",
        )
    )

    if query:
        events = events.filter(
            Q(title__icontains=query)
            | Q(category__name__icontains=query)
            | Q(venue__name__icontains=query)
            | Q(organizer__name__icontains=query)
        )

    page = _paginate(
        request,
        events,
        15,
    )

    return render(
        request,
        "dashboard/event_list.html",
        {
            "page": page,
            "events": page.object_list,
            "query": query,
        },
    )


@dashboard_required
def event_create(request):
    form = EventForm(
        request.POST or None,
    )

    if request.method == "POST" and form.is_valid():
        event = form.save()

        messages.success(
            request,
            (
                f"Мероприятие «{event.title}» "
                "создано."
            ),
        )

        return redirect(
            "dashboard:event_list",
        )

    return render(
        request,
        "dashboard/event_form.html",
        {
            "form": form,
            "page_title": (
                "Новое мероприятие"
            ),
            "submit_text": "Создать",
        },
    )


@dashboard_required
def event_update(request, event_id):
    event = get_object_or_404(
        Event,
        event_id=event_id,
    )

    form = EventForm(
        request.POST or None,
        instance=event,
    )

    if request.method == "POST" and form.is_valid():
        event = form.save()

        messages.success(
            request,
            (
                f"Мероприятие «{event.title}» "
                "обновлено."
            ),
        )

        return redirect(
            "dashboard:event_list",
        )

    return render(
        request,
        "dashboard/event_form.html",
        {
            "form": form,
            "event": event,
            "page_title": (
                "Изменение мероприятия"
            ),
            "submit_text": "Сохранить",
        },
    )


@dashboard_required
def event_delete(request, event_id):
    event = get_object_or_404(
        Event,
        event_id=event_id,
    )

    related_seats_count = (
        event.event_seats.count()
    )

    if request.method == "POST":
        if related_seats_count:
            messages.error(
                request,
                (
                    "Нельзя удалить мероприятие, "
                    "пока к нему привязаны места."
                ),
            )

            return redirect(
                "dashboard:event_list",
            )

        try:
            title = event.title
            event.delete()

        except IntegrityError:
            messages.error(
                request,
                (
                    "Удаление невозможно: "
                    "мероприятие используется "
                    "в других таблицах."
                ),
            )

        else:
            messages.success(
                request,
                (
                    f"Мероприятие «{title}» "
                    "удалено."
                ),
            )

        return redirect(
            "dashboard:event_list",
        )

    return render(
        request,
        "dashboard/event_confirm_delete.html",
        {
            "event": event,
            "related_seats_count": (
                related_seats_count
            ),
        },
    )


@dashboard_required
def order_list(request):
    query = request.GET.get(
        "query",
        "",
    ).strip()

    status = request.GET.get(
        "status",
        "",
    ).strip()

    orders = (
        Order.objects
        .select_related("customer")
        .prefetch_related("tickets")
        .order_by("-order_date")
    )

    if query:
        orders = orders.filter(
            Q(
                customer__full_name__icontains=(
                    query
                ),
            )
            | Q(
                customer__email__icontains=query,
            )
        )

        if query.isdigit():
            orders = orders | (
                Order.objects
                .filter(order_id=int(query))
                .select_related("customer")
                .prefetch_related("tickets")
            )

    if status:
        orders = orders.filter(
            status=status,
        )

    page = _paginate(
        request,
        orders,
        20,
    )

    return render(
        request,
        "dashboard/order_list.html",
        {
            "page": page,
            "orders": page.object_list,
            "query": query,
            "status": status,
            "status_choices": (
                Order.STATUS_CHOICES
            ),
        },
    )


@dashboard_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order,
        order_id=order_id,
    )

    order = get_order_with_details(
        order_id=order.order_id,
    )

    return render(
        request,
        "dashboard/order_detail.html",
        {
            "order": order,
        },
    )


@dashboard_required
def order_cancel(request, order_id):
    if request.method != "POST":
        raise Http404

    order = get_object_or_404(
        Order,
        order_id=order_id,
    )

    try:
        cancel_order(
            order_id=order.order_id,
        )

    except PurchaseError as error:
        messages.error(
            request,
            str(error),
        )

    else:
        messages.success(
            request,
            "Заказ отменён оператором.",
        )

    return redirect(
        "dashboard:order_detail",
        order_id=order.order_id,
    )


@dashboard_required
def user_list(request):
    query = request.GET.get(
        "query",
        "",
    ).strip()

    customers = Customer.objects.all()

    if query:
        customers = customers.filter(
            Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
        )

    customers = customers.annotate(
        orders_count=Count("orders"),
    ).order_by("full_name")

    page = _paginate(
        request,
        customers,
        20,
    )

    return render(
        request,
        "dashboard/user_list.html",
        {
            "page": page,
            "customers": page.object_list,
            "query": query,
        },
    )


@dashboard_required
def review_list(request):
    query = request.GET.get(
        "query",
        "",
    ).strip()

    rating = request.GET.get(
        "rating",
        "",
    ).strip()

    reviews = (
        Review.objects
        .select_related(
            "customer",
            "event",
        )
        .order_by("-review_date")
    )

    if query:
        reviews = reviews.filter(
            Q(
                customer__full_name__icontains=(
                    query
                ),
            )
            | Q(
                event__title__icontains=query,
            )
            | Q(
                comment__icontains=query,
            )
        )

    if rating.isdigit():
        reviews = reviews.filter(
            rating=int(rating),
        )

    page = _paginate(
        request,
        reviews,
        20,
    )

    return render(
        request,
        "dashboard/review_list.html",
        {
            "page": page,
            "reviews": page.object_list,
            "query": query,
            "rating": rating,
        },
    )


@dashboard_required
def review_delete(request, review_id):
    if request.method != "POST":
        raise Http404

    review = get_object_or_404(
        Review,
        review_id=review_id,
    )

    review.delete()

    messages.success(
        request,
        "Отзыв удалён.",
    )

    return redirect(
        "dashboard:review_list",
    )


@dashboard_required
def statistics(request):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                event_id,
                title,
                tickets_sold,
                revenue,
                avg_rating
            FROM dbo.v_event_revenue
            ORDER BY revenue DESC, title
            """
        )

        event_revenue = _cursor_rows(
            cursor,
        )

        cursor.execute(
            """
            SELECT
                venue_id,
                venue,
                events_cnt,
                total_places,
                sold_places,
                load_percent
            FROM dbo.v_venue_load
            ORDER BY load_percent DESC, venue
            """
        )

        venue_load = _cursor_rows(
            cursor,
        )

    totals = {
        "revenue": sum(
            row["revenue"] or 0
            for row in event_revenue
        ),

        "tickets": sum(
            row["tickets_sold"] or 0
            for row in event_revenue
        ),

        "events": len(
            event_revenue
        ),
    }

    return render(
        request,
        "dashboard/statistics.html",
        {
            "event_revenue": event_revenue,
            "venue_load": venue_load,
            "totals": totals,
        },
    )