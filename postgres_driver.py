"""
Драйвер PostgreSQL для ДЗ (уровень «Средний», опционально *).
Соединение через .env, CRUD для users/orders, агрегация get_user_totals.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor
from psycopg2.extensions import connection as PgConnection

CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
  id   SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  age  INT CHECK (age >= 0)
);
"""

CREATE_ORDERS = """
CREATE TABLE IF NOT EXISTS orders (
  id         SERIAL PRIMARY KEY,
  user_id    INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  amount     NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);
"""

USER_TOTALS_QUERY = """
SELECT
    u.id,
    u.name,
    u.age,
    COALESCE(SUM(o.amount), 0) AS total_amount
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id, u.name, u.age
ORDER BY total_amount DESC;
"""


def get_connection_params() -> dict[str, str]:
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "database": os.getenv("DB_NAME", "test_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
    }


class PostgresDriver:
    """Соединение и операции с таблицами users / orders."""

    def __init__(self, env_file: str | Path | None = None) -> None:
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        self._params = get_connection_params()
        self._conn: PgConnection | None = None

    def connect(self) -> PgConnection:
        if self._conn is None or self._conn.closed:
            self._conn = psycopg2.connect(**self._params)
        return self._conn

    def close(self) -> None:
        if self._conn is not None and not self._conn.closed:
            self._conn.close()
        self._conn = None

    def __enter__(self) -> PostgresDriver:
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None and self._conn is not None:
            self._conn.rollback()
        self.close()

    def _cursor(self):
        return self.connect().cursor(cursor_factory=RealDictCursor)

    def create_tables(self, *, recreate: bool = False) -> None:
        """Создаёт таблицы users и orders в public."""
        try:
            with self._cursor() as cur:
                if recreate:
                    cur.execute("DROP TABLE IF EXISTS orders CASCADE;")
                    cur.execute("DROP TABLE IF EXISTS users CASCADE;")
                cur.execute(CREATE_USERS)
                cur.execute(CREATE_ORDERS)
            self.connect().commit()
        except psycopg2.Error:
            if self._conn is not None:
                self._conn.rollback()
            raise

    def add_user(self, name: str, age: int) -> int:
        """Добавляет пользователя. Возвращает id."""
        try:
            with self._cursor() as cur:
                cur.execute(
                    "INSERT INTO users (name, age) VALUES (%s, %s) RETURNING id",
                    (name, age),
                )
                user_id = cur.fetchone()["id"]
            self.connect().commit()
            return user_id
        except psycopg2.Error:
            if self._conn is not None:
                self._conn.rollback()
            raise

    def add_order(self, user_id: int, amount: float) -> int:
        """Добавляет заказ. Возвращает id заказа."""
        try:
            with self._cursor() as cur:
                cur.execute(
                    "INSERT INTO orders (user_id, amount) VALUES (%s, %s) RETURNING id",
                    (user_id, amount),
                )
                order_id = cur.fetchone()["id"]
            self.connect().commit()
            return order_id
        except psycopg2.Error:
            if self._conn is not None:
                self._conn.rollback()
            raise

    def get_user_totals(self) -> list[dict[str, Any]]:
        """
        Сумма заказов по каждому пользователю (LEFT JOIN + SUM).
        Все пользователи, даже без заказов; сортировка по сумме DESC.
        """
        try:
            with self._cursor() as cur:
                cur.execute(USER_TOTALS_QUERY)
                rows = cur.fetchall()
            return [dict(row) for row in rows]
        except psycopg2.Error:
            if self._conn is not None:
                self._conn.rollback()
            raise
