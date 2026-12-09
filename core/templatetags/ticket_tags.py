from django import template

from core.decorators import user_has_group
from core.utils import format_tenge


register = template.Library()


@register.filter
def tenge(value):
    return format_tenge(value)


@register.filter
def has_group(user, group_name):
    return user_has_group(
        user,
        group_name,
    )


@register.filter
def status_class(status):
    mapping = {
        "new": "status-new",
        "paid": "status-paid",
        "cancelled": "status-cancelled",
        "reserved": "status-new",
        "success": "status-paid",
        "pending": "status-new",
        "failed": "status-cancelled",
        "refunded": "status-cancelled",
    }

    return mapping.get(
        status,
        "status-new",
    )