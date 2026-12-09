from django.test import TestCase

from accounts.models import Customer
from events.models import (
    Event,
    EventSeat,
)
from orders.models import Order


class DatabaseConnectionTests(TestCase):
    databases = {
        "default",
    }

    def test_event_model_uses_correct_table(self):
        self.assertEqual(
            Event._meta.db_table,
            "events",
        )

    def test_event_seat_model_uses_correct_table(
        self,
    ):
        self.assertEqual(
            EventSeat._meta.db_table,
            "event_seats",
        )

    def test_customer_model_uses_correct_table(
        self,
    ):
        self.assertEqual(
            Customer._meta.db_table,
            "users",
        )

    def test_order_model_uses_correct_table(self):
        self.assertEqual(
            Order._meta.db_table,
            "orders",
        )