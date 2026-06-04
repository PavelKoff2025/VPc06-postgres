"""
Тестовое подключение к PostgreSQL.

Скопируйте .envExample в .env и укажите свой пароль:
  cp .envExample .env
"""

import os
import sys

import psycopg2
from dotenv import load_dotenv
from psycopg2 import OperationalError

load_dotenv()


def get_connection_params() -> dict:
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "dbname": os.getenv("DB_NAME", "test_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
    }


def test_connection() -> bool:
    params = get_connection_params()
    print("Параметры подключения:")
    print(f"  host={params['host']}, port={params['port']}")
    print(f"  dbname={params['dbname']}, user={params['user']}")
    print()

    try:
        with psycopg2.connect(**params) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT version();")
                version = cur.fetchone()[0]

                cur.execute("SELECT current_database(), current_user;")
                db_name, db_user = cur.fetchone()

        print("Подключение успешно!")
        print(f"  База: {db_name}")
        print(f"  Пользователь: {db_user}")
        print(f"  Версия PostgreSQL: {version}")
        return True

    except OperationalError as e:
        print("Ошибка подключения к PostgreSQL:", file=sys.stderr)
        print(f"  {e}", file=sys.stderr)
        print(file=sys.stderr)
        print(
            "Проверьте: запущен ли сервер, создана ли база test_db, верны ли данные в .env.",
            file=sys.stderr,
        )
        return False


if __name__ == "__main__":
    ok = test_connection()
    sys.exit(0 if ok else 1)
