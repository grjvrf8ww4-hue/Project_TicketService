from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class PurchasePageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="purchase_test_user",
            password="StrongTestPassword2026!",
            email="purchase-test@example.com",
        )

    def test_orders_require_login(self):
        response = self.client.get(
            reverse("orders:order_list"),
        )

        self.assertEqual(
            response.status_code,
            302,
        )

    def test_ticket_list_requires_login(self):
        response = self.client.get(
            reverse("orders:ticket_list"),
        )

        self.assertEqual(
            response.status_code,
            302,
        )

    def test_checkout_requires_login(self):
        response = self.client.get(
            reverse("orders:checkout"),
        )

        self.assertEqual(
            response.status_code,
            302,
        )