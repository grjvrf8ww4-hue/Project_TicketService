from django.contrib.auth.models import (
    AnonymousUser,
    Group,
    User,
)
from django.test import TestCase

from core.decorators import user_has_group


class PermissionTests(TestCase):
    def setUp(self):
        self.operator_group = (
            Group.objects.create(
                name="OperatorTest",
            )
        )

        self.user = User.objects.create_user(
            username="permission_test_user",
            password="StrongTestPassword2026!",
        )

    def test_anonymous_user_has_no_group(self):
        self.assertFalse(
            user_has_group(
                AnonymousUser(),
                "Operator",
            ),
        )

    def test_user_without_group_is_denied(self):
        self.assertFalse(
            user_has_group(
                self.user,
                "OperatorTest",
            ),
        )

    def test_user_with_group_is_allowed(self):
        self.user.groups.add(
            self.operator_group,
        )

        self.assertTrue(
            user_has_group(
                self.user,
                "OperatorTest",
            ),
        )

    def test_superuser_is_allowed(self):
        self.user.is_superuser = True
        self.user.save()

        self.assertTrue(
            user_has_group(
                self.user,
                "AnyGroup",
            ),
        )