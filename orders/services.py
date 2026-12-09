from django.db import connection

from .models import Order


class PurchaseError(Exception):
    pass


def buy_ticket(
    *,
    customer_id,
    event_seat_id,
    payment_method,
):
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DECLARE @created_order_id INT;

                EXEC dbo.usp_BuyTicket
                    @user_id = %s,
                    @event_seat_id = %s,
                    @method = %s,
                    @order_id = @created_order_id OUTPUT;

                SELECT @created_order_id;
                """,
                [
                    customer_id,
                    event_seat_id,
                    payment_method,
                ],
            )

            row = cursor.fetchone()

            if row is None or row[0] is None:
                raise PurchaseError(
                    "Не удалось получить номер заказа."
                )

            order_id = int(row[0])

    except Exception as error:
        raise PurchaseError(
            _friendly_database_error(error)
        ) from error

    return get_order_with_details(
        order_id=order_id,
    )


def cancel_order(order_id):
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                EXEC dbo.usp_CancelOrder
                    @order_id = %s
                """,
                [order_id],
            )

    except Exception as error:
        raise PurchaseError(
            _friendly_database_error(error)
        ) from error

    return get_order_with_details(
        order_id=order_id,
    )


def get_order_with_details(order_id):
    return (
        Order.objects
        .select_related(
            "customer",
        )
        .prefetch_related(
            "tickets__event_seat__event",
            "tickets__event_seat__event__venue",
            "tickets__event_seat__seat",
            "payments",
        )
        .get(
            order_id=order_id,
        )
    )


def get_customer_orders(customer_id):
    return (
        Order.objects
        .filter(
            customer_id=customer_id,
        )
        .select_related(
            "customer",
        )
        .prefetch_related(
            "tickets__event_seat__event",
            "tickets__event_seat__event__venue",
            "tickets__event_seat__seat",
            "payments",
        )
        .order_by(
            "-order_date",
        )
    )


def _friendly_database_error(error):
    text = str(error)

    known_messages = [
        "Пользователь не найден",
        "Место мероприятия не найдено",
        "Место уже занято или забронировано",
        "Заказ не найден",
        "Заказ уже отменён",
        (
            "Нельзя отменить заказ "
            "на прошедшее мероприятие"
        ),
    ]

    for message in known_messages:
        if message in text:
            return message

    return (
        "Операция не выполнена. "
        "Проверьте данные и попробуйте ещё раз."
    )