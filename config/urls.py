from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


admin.site.site_header = (
    "NIGHTPASS — управление"
)

admin.site.site_title = "NIGHTPASS"

admin.site.index_title = (
    "Панель администратора"
)


urlpatterns = [
    path(
        "admin/",
        admin.site.urls,
    ),

    path(
        "",
        include("events.urls"),
    ),

    path(
        "accounts/",
        include("accounts.urls"),
    ),

    path(
        "orders/",
        include("orders.urls"),
    ),

    path(
        "dashboard/",
        include("dashboard.urls"),
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )