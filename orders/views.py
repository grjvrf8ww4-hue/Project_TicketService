from django.contrib import messages
from django.contrib.auth.decorators import (
    login_required,
)
from django.http import Http404
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from accounts.services import (
    get_customer_for_auth_user,
)
from events.models import EventSeat

from .forms import CheckoutForm
from .models import Order, Ticket
from .services import (
    PurchaseError,
    buy_ticket,
    cancel_order,
    get_customer_orders,
    get_order_with_details,
)


def _get_required_customer(request):
    customer = get_customer_for_auth_user(
        request.user,
    )

    if customer is None:
        messages.error(
            request,
            (
                "Профиль покупателя не найден. "
                "Проверьте почту в профиле."
            ),
        )

    return customer


@login_required
def checkout(request):
    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    if request.method == "POST":
        seat_id = request.POST.get(
            "event_seat_id",
        )

    else:
        seat_id = request.GET.get(
            "seat",
        )

    if not seat_id:
        messages.error(
            request,
            "Сначала выберите место.",
        )

        return redirect(
            "events:event_list",
        )

    event_seat = get_object_or_404(
        EventSeat.objects.select_related(
            "event",
            "event__venue",
            "event__category",
            "seat",
        ),
        event_seat_id=seat_id,
    )

    initial = {
        "event_seat_id": (
            event_seat.event_seat_id
        ),
    }

    form = CheckoutForm(
        request.POST or None,
        initial=initial,
    )

    if request.method == "POST" and form.is_valid():
        try:
            order = buy_ticket(
                customer_id=customer.user_id,
                event_seat_id=(
                    form.cleaned_data[
                        "event_seat_id"
                    ]
                ),
                payment_method=(
                    form.cleaned_data[
                        "payment_method"
                    ]
                ),
            )

        except PurchaseError as error:
            messages.error(
                request,
                str(error),
            )

            return redirect(
                "events:seat_selection",
                event_id=event_seat.event_id,
            )

        messages.success(
            request,
            "Билет успешно оформлен.",
        )

        return redirect(
            "orders:success",
            order_id=order.order_id,
        )

    context = {
        "form": form,
        "event_seat": event_seat,
        "event": event_seat.event,
        "seat": event_seat.seat,
        "customer": customer,
    }

    return render(
        request,
        "orders/checkout.html",
        context,
    )


@login_required
def success(request, order_id):
    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    order = get_object_or_404(
        get_customer_orders(
            customer.user_id,
        ),
        order_id=order_id,
    )

    ticket = order.tickets.first()

    return render(
        request,
        "orders/success.html",
        {
            "order": order,
            "ticket": ticket,
        },
    )


@login_required
def order_list(request):
    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    orders = get_customer_orders(
        customer.user_id,
    )

    return render(
        request,
        "orders/order_list.html",
        {
            "orders": orders,
            "customer": customer,
        },
    )


@login_required
def order_detail(request, order_id):
    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    order = get_object_or_404(
        get_customer_orders(
            customer.user_id,
        ),
        order_id=order_id,
    )

    return render(
        request,
        "orders/order_detail.html",
        {
            "order": order,
        },
    )


@login_required
def ticket_list(request):
    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    tickets = (
        Ticket.objects
        .filter(
            order__customer=customer,
        )
        .select_related(
            "order",
            "event_seat",
            "event_seat__event",
            "event_seat__event__venue",
            "event_seat__seat",
        )
        .order_by(
            "-order__order_date",
        )
    )

    return render(
        request,
        "orders/ticket_list.html",
        {
            "tickets": tickets,
        },
    )


@login_required
def ticket_detail(request, ticket_id):
    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "order",
            "order__customer",
            "event_seat",
            "event_seat__event",
            "event_seat__event__venue",
            "event_seat__seat",
        ),
        ticket_id=ticket_id,
        order__customer=customer,
    )

    return render(
        request,
        "orders/ticket.html",
        {
            "ticket": ticket,
            "order": ticket.order,
            "event": ticket.event,
            "seat": ticket.seat,
        },
    )


@login_required
def order_cancel(request, order_id):
    if request.method != "POST":
        raise Http404

    customer = _get_required_customer(
        request,
    )

    if customer is None:
        return redirect(
            "accounts:profile",
        )

    order = get_object_or_404(
        Order,
        order_id=order_id,
        customer=customer,
    )

    if not order.can_be_cancelled:
        messages.warning(
            request,
            "Этот заказ нельзя отменить.",
        )

        return redirect(
            "orders:order_detail",
            order_id=order.order_id,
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
            "Заказ отменён.",
        )

    return redirect(
        "orders:order_detail",
        order_id=order.order_id,
    )