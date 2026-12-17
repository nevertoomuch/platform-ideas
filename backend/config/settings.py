import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = False
ALLOWED_HOSTS = [s.strip() for s in os.getenv("ALLOWED_HOSTS", "localhost").split(",")]
ALLOWED_HOSTS.append("127.0.0.1")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "appeals",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
# Установщик Timeweb создаёт приватный файл рядом с manage.py.
timeweb_file = BASE_DIR / ".timeweb.json"
if timeweb_file.is_file():
    timeweb = json.loads(timeweb_file.read_text(encoding="utf-8"))
    SECRET_KEY = timeweb["secret_key"]
    ALLOWED_HOSTS = [timeweb["domain"], "www." + timeweb["domain"]]
    FORCE_SCRIPT_NAME = ""
    DATABASES = {"default": {
        "ENGINE": "mysql.connector.django",
        "NAME": timeweb["database"],
        "USER": timeweb["database"],
        "PASSWORD": timeweb["password"],
        "HOST": "127.0.0.1",
        "PORT": 3306,
        "OPTIONS": {"charset": "utf8mb4", "sql_mode": "STRICT_TRANS_TABLES"},
    }}
else:
    SECRET_KEY = Path("/run/django/secret").read_text().strip()
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "ideas",
        "USER": "ideas",
        "PASSWORD": Path("/run/db/secret").read_text().strip(),
        "HOST": "db",
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name}
    for name in (
        "UserAttributeSimilarityValidator", "MinimumLengthValidator",
        "CommonPasswordValidator", "NumericPasswordValidator",
    )
]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "ru"
TIME_ZONE = "Asia/Krasnoyarsk"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
if timeweb_file.is_file():
    STATIC_ROOT = BASE_DIR.parent / "public_html" / "static"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = timeweb_file.is_file() or os.getenv("HTTPS_ONLY") == "1"
if SESSION_COOKIE_SECURE:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = 3600
    CSRF_TRUSTED_ORIGINS = ["https://" + host for host in ALLOWED_HOSTS]
