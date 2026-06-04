"""
ДЗ — уровень «Средний», шаг 3.
Агрегирующий запрос: сумма заказов по каждому пользователю.
LEFT JOIN — все пользователи, даже без заказов. Сортировка по сумме DESC.
"""

import psycopg2
from dotenv import load_dotenv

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


def fetch_orders_sum_by_user() -> list[tuple]:
    params = get_connection_params()

    with psycopg2.connect(**params) as conn:
        with conn.cursor() as cur:
            cur.execute(AGGREGATE_QUERY)
            rows = cur.fetchall()

    return rows


def main() -> None:
    print("ДЗ «Средний» — шаг 3: JOIN + SUM (сумма заказов по пользователю)\n")
    print("Запрос:")
    print(AGGREGATE_QUERY)

    rows = fetch_orders_sum_by_user()

    print("\nРезультат (сортировка по сумме ↓):\n")
    print(f"{'id':<4} {'name':<12} {'age':<5} {'total_amount':>14}")
    print("-" * 40)

    for user_id, name, age, total in rows:
        print(f"{user_id:<4} {name:<12} {age:<5} {float(total):>14.2f}")

    print(f"\nВсего пользователей в выборке: {len(rows)}")
    print("(LEFT JOIN: пользователи без заказов тоже показаны, сумма = 0)")


if __name__ == "__main__":
    main()
