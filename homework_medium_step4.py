"""
ДЗ — уровень «Средний», шаг 4.
Обработка psycopg2.Error и гарантированное закрытие соединения (finally).
"""

from typing import Callable

import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection as PgConnection

from db_driver.driver import get_connection_params

load_dotenv()

AGGREGATE_QUERY = """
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


def run_with_connection(
    callback: Callable[[PgConnection], object],
    *,
    read_only: bool = True,
) -> object | None:
    """
    Выполняет callback(conn) с обработкой psycopg2.Error.
    Соединение закрывается в finally в любом случае.
    """
    params = get_connection_params()
    conn: PgConnection | None = None

    try:
        conn = psycopg2.connect(**params)
        result = callback(conn)

        if not read_only:
            conn.commit()

        return result

    except psycopg2.Error as e:
        if conn is not None:
            conn.rollback()
        print(f"Ошибка PostgreSQL [{e.pgcode}]: {e.pgerror or e}")
        return None

    finally:
        if conn is not None and not conn.closed:
            conn.close()
            print("Соединение закрыто (finally).")


def print_aggregate_report(conn: PgConnection) -> list[tuple]:
    with conn.cursor() as cur:
        cur.execute(AGGREGATE_QUERY)
        rows = cur.fetchall()

    print("\nРезультат JOIN + SUM (сортировка по сумме ↓):\n")
    print(f"{'id':<4} {'name':<12} {'age':<5} {'total_amount':>14}")
    print("-" * 40)
    for user_id, name, age, total in rows:
        print(f"{user_id:<4} {name:<12} {age:<5} {float(total):>14.2f}")

    return rows


def demo_invalid_query(conn: PgConnection) -> None:
    """Намеренно неверный SQL — для демонстрации перехвата psycopg2.Error."""
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM table_that_does_not_exist")


def main() -> None:
    print("ДЗ «Средний» — шаг 4: psycopg2.Error + закрытие соединения\n")

    print("=== 1. Успешный запрос (шаг 3) ===")
    rows = run_with_connection(print_aggregate_report)
    if rows is not None:
        print(f"\nПолучено строк: {len(rows)}")

    print("\n=== 2. Демонстрация обработки ошибки ===")
    result = run_with_connection(demo_invalid_query)
    if result is None:
        print("Ошибка обработана, программа продолжает работу.")

    print("\nГотово.")


if __name__ == "__main__":
    main()
