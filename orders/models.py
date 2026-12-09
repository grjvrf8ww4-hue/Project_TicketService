from django.db import models


class Order(models.Model):
    STATUS_NEW = "new"
    STATUS_PAID = "paid"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_NEW, "Новый"),
        (STATUS_PAID, "Оплачен"),
        (STATUS_CANCELLED, "Отменён"),
    ]

    order_id = models.AutoField(
        primary_key=True,
    )

    customer = models.ForeignKey(
        "accounts.Customer",
        models.DO_NOTHING,
        db_column="user_id",
        related_name="orders",
    )

    order_date = models.DateTimeField()

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )

    class Meta:
        managed = False
        db_table = "orders"
        ordering = ["-order_date"]
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):
        return f"Заказ №{self.order_id}"

    @property
    def is_paid(self):
        return self.status == self.STATUS_PAID

    @property
    def is_cancelled(self):
        return self.status == self.STATUS_CANCELLED

    @property
    def can_be_cancelled(self):
        return self.status in {
            self.STATUS_NEW,
            self.STATUS_PAID,
        }

    @property
    def event(self):
        first_ticket = self.tickets.select_related(
            "event_seat__event",
        ).first()

        if first_ticket is None:
            return None

        return first_ticket.event_seat.event


class Ticket(models.Model):
    STATUS_RESERVED = "reserved"
    STATUS_PAID = "paid"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_RESERVED, "Зарезервирован"),
        (STATUS_PAID, "Оплачен"),
        (STATUS_CANCELLED, "Отменён"),
    ]

    ticket_id = models.AutoField(
        primary_key=True,
    )

    order = models.ForeignKey(
        Order,
        models.DO_NOTHING,
        db_column="order_id",
        related_name="tickets",
    )

    event_seat = models.ForeignKey(
        "events.EventSeat",
        models.DO_NOTHING,
        db_column="event_seat_id",
        related_name="tickets",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_RESERVED,
    )

    class Meta:
        managed = False
        db_table = "tickets"
        ordering = ["ticket_id"]
        verbose_name = "Билет"
        verbose_name_plural = "Билеты"

    def __str__(self):
        return f"Билет №{self.ticket_id}"

    @property
    def event(self):
        return self.event_seat.event

    @property
    def seat(self):
        return self.event_seat.seat

    @property
    def price(self):
        return self.event_seat.price


class Payment(models.Model):
    METHOD_CARD = "card"
    METHOD_KASPI = "kaspi"
    METHOD_CASH = "cash"

    METHOD_CHOICES = [
        (METHOD_CARD, "Банковская карта"),
        (METHOD_KASPI, "Kaspi"),
        (METHOD_CASH, "Наличные"),
    ]

    STATUS_PENDING = "pending"
    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Ожидает оплаты"),
        (STATUS_SUCCESS, "Успешно"),
        (STATUS_FAILED, "Ошибка"),
    ]

    payment_id = models.AutoField(
        primary_key=True,
    )

    order = models.ForeignKey(
        Order,
        models.DO_NOTHING,
        db_column="order_id",
        related_name="payments",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    payment_date = models.DateTimeField()

    method = models.CharField(
        max_length=30,
        choices=METHOD_CHOICES,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )

    class Meta:
        managed = False
        db_table = "payments"
        ordering = ["-payment_date"]
        verbose_name = "Платёж"
        verbose_name_plural = "Платежи"

    def __str__(self):
        return f"Платёж №{self.payment_id}"