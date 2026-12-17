import json
import os
import re
import secrets
import subprocess
import sys
from getpass import getpass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR / "backend"
PACKAGES_DIR = BASE_DIR / "packages"
SETTINGS_FILE = BACKEND_DIR / ".timeweb.json"
DEFAULT_DOMAIN = "sibsutis-idea.ru"
DOMAIN_PATTERN = re.compile(r"[a-z0-9-]+(?:[.][a-z0-9-]+)+")


def open_private(path: str, flags: int) -> int:
    return os.open(path, flags, 0o600)


def check_environment_and_install_deps() -> None:
    if sys.version_info < (3, 10):
        sys.exit("Нужен Python 3.10+.")

    if "public_html" in BASE_DIR.parts:
        sys.exit("Распакуйте архив вне public_html.")
    if not (BASE_DIR / "public_html/.htaccess").exists():
        sys.exit("Не найден public_html/.htaccess.")
    sys.path[:0] = [str(BACKEND_DIR), str(PACKAGES_DIR)]
    marker_file = PACKAGES_DIR / ".mysql-connector-installed"
    if not marker_file.exists():
        print("Установка пакетов...")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--no-cache-dir",
                "--disable-pip-version-check",
                "--only-binary=:all:",
                "--no-compile",
                "--progress-bar",
                "off",
                "--upgrade",
                "--target",
                str(PACKAGES_DIR),
                "-r",
                str(BASE_DIR / "requirements.txt"),
            ],
            check=True,
        )
        marker_file.touch()


def setup_config() -> None:
    from mysql import connector
    if SETTINGS_FILE.exists():
        saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if "--configure" not in sys.argv:
            return
    else:
        saved = {}

    fallback_domain = saved.get("domain", DEFAULT_DOMAIN)
    domain = input(f"Домен [{fallback_domain}]: ").strip().lower() or fallback_domain
    if not DOMAIN_PATTERN.fullmatch(domain):
        sys.exit(f"Неверный домен. Пример: {DEFAULT_DOMAIN}")

    db_name = input("База MySQL: ").strip()
    db_pass = getpass("Пароль MySQL: ")
    if not db_name or not db_pass:
        sys.exit("Введите имя базы и пароль.")

    try:
        connection = connector.connect(
            host="127.0.0.1",
            user=db_name,
            password=db_pass,
            database=db_name,
            charset="utf8mb4",
            connection_timeout=10,
        )
    except connector.Error as err:
        sys.exit(f"Ошибка MySQL ({err.errno}). Проверьте доступы.")

    try:
        with connection.cursor() as cur:
            cur.execute("SELECT VERSION(), @@character_set_database")
            version_str, charset = cur.fetchone()
            print(f"MySQL {version_str} ({charset})")
            parsed_ver = tuple(map(int, version_str.split("-")[0].split(".")[:3]))
            if parsed_ver < (8, 0, 11):
                sys.exit("Нужен MySQL 8.0.11+.")
            if charset != "utf8mb4":
                sys.exit("Нужна кодировка utf8mb4.")
            cur.execute("SHOW TABLES")
            existing_tables = {row[0] for row in cur.fetchall()}
            is_same_db = db_name == saved.get("database") and "django_migrations" in existing_tables
            if existing_tables and not is_same_db:
                sys.exit("База не пуста. Выберите новую БД.")
    finally:
        connection.close()

    payload = {
        "domain": domain,
        "database": db_name,
        "password": db_pass,
        "secret_key": saved.get("secret_key") or secrets.token_urlsafe(64),
    }
    tmp_file = SETTINGS_FILE.with_suffix(".tmp")
    with open(tmp_file, "w", encoding="utf-8", opener=open_private) as f:
        json.dump(payload, f)
    os.replace(tmp_file, SETTINGS_FILE)


def run_installer() -> None:
    check_environment_and_install_deps()
    setup_config()

    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
    import django
    django.setup()
    from django.conf import settings
    from django.contrib.auth.models import User
    from django.core.management import call_command
    call_command("check")
    call_command("migrate", interactive=False)
    call_command("collectstatic", interactive=False, verbosity=0)
    if not User.objects.filter(is_superuser=True, is_active=True).exists():
        print("Создание администратора:")
        call_command("createsuperuser")
    if not User.objects.filter(is_superuser=True, is_active=True).exists():
        sys.exit("Администратор не создан.")
    (BASE_DIR / "public_html/wsgi.py").touch()
    print(f"Готово: https://{settings.ALLOWED_HOSTS[0]}")


if __name__ == "__main__":
    run_installer()
