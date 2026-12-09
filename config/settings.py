import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "django-insecure-local-fallback-key",
)

DEBUG = (
    os.getenv("DJANGO_DEBUG", "False").lower()
    in ("true", "1", "yes")
)

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "127.0.0.1,localhost",
    ).split(",")
    if host.strip()
]


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "core.apps.CoreConfig",
    "events.apps.EventsConfig",
    "accounts.apps.AccountsConfig",
    "orders.apps.OrdersConfig",
    "dashboard.apps.DashboardConfig",
]


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.middleware.RequestLogMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


ROOT_URLCONF = "config.urls"


TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",

                "core.context_processors.site_settings",
            ],
        },
    },
]


WSGI_APPLICATION = "config.wsgi.application"

ASGI_APPLICATION = "config.asgi.application"


DATABASES = {
    "default": {
        "ENGINE": "mssql",

        "NAME": os.getenv(
            "DB_NAME",
            "TicketService",
        ),

        "HOST": os.getenv(
            "DB_HOST",
            r"DESKTOP-OJB3R7E\SQLEXPRESS",
        ),

        "PORT": "",

        "OPTIONS": {
            "driver": os.getenv(
                "DB_DRIVER",
                "ODBC Driver 18 for SQL Server",
            ),

            "extra_params": (
                "TrustServerCertificate="
                + os.getenv(
                    "DB_TRUST_CERTIFICATE",
                    "yes",
                )
                + ";Trusted_Connection=yes"
            ),
        },
    },
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


LANGUAGE_CODE = "ru"

TIME_ZONE = "Asia/Qyzylorda"

USE_I18N = True

USE_TZ = False


STATIC_URL = "static/"

STATIC_ROOT = BASE_DIR / "staticfiles"

STATICFILES_DIRS = [
    BASE_DIR / "static",

    (
        "posters",
        BASE_DIR / "posters",
    ),
]


MEDIA_URL = "media/"

MEDIA_ROOT = BASE_DIR / "media"


STORAGES = {
    "default": {
        "BACKEND": (
            "django.core.files.storage."
            "FileSystemStorage"
        ),
    },

    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage."
            "CompressedManifestStaticFilesStorage"
        ),
    },
}


DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


LOGIN_URL = "accounts:login"

LOGIN_REDIRECT_URL = "events:home"

LOGOUT_REDIRECT_URL = "events:home"


SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SAMESITE = "Lax"

X_FRAME_OPTIONS = "DENY"


MESSAGE_TAGS = {
    10: "info",
    20: "info",
    25: "success",
    30: "warning",
    40: "error",
}


LOG_DIRECTORY = BASE_DIR / "logs"

LOG_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)


LOGGING = {
    "version": 1,

    "disable_existing_loggers": False,

    "formatters": {
        "standard": {
            "format": (
                "{levelname} "
                "{asctime} "
                "{name} "
                "{message}"
            ),

            "style": "{",
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",

            "formatter": "standard",
        },

        "file": {
            "class": "logging.handlers.RotatingFileHandler",

            "filename": (
                LOG_DIRECTORY
                / "ticket_service.log"
            ),

            "maxBytes": 1_048_576,

            "backupCount": 5,

            "encoding": "utf-8",

            "formatter": "standard",
        },
    },

    "loggers": {
        "django": {
            "handlers": [
                "console",
                "file",
            ],

            "level": "INFO",

            "propagate": False,
        },

        "ticket_service": {
            "handlers": [
                "console",
                "file",
            ],

            "level": "INFO",

            "propagate": False,
        },
    },
}