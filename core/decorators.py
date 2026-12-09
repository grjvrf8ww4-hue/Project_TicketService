from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def user_has_group(user, group_names):
    if not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    if isinstance(group_names, str):
        group_names = [group_names]

    return user.groups.filter(
        name__in=group_names,
    ).exists()


def groups_required(*group_names):
    def decorator(view_function):
        @wraps(view_function)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect(
                    "accounts:login",
                )

            if not user_has_group(
                request.user,
                group_names,
            ):
                messages.error(
                    request,
                    (
                        "У вас недостаточно прав "
                        "для этой страницы."
                    ),
                )

                return redirect(
                    "events:home",
                )

            return view_function(
                request,
                *args,
                **kwargs,
            )

        return wrapper

    return decorator