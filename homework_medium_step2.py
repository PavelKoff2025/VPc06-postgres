"""
ДЗ — уровень «Средний», шаг 2.
Добавление пользователей и заказов через параметризованные запросы (%s)
в одной транзакции (with conn:).
"""

import psycopg2
from dotenv import load_dotenv

from db_driver.driver import get_connection_params

load_dotenv()

USERS_DATA = [
    ("Иван", 25),
    ("Мария", 31),
    ("Алексей", 22),
    ("Елена", 28),
]

# (индекс пользователя в USERS_DATA, сумма заказа)
ORDERS_DATA = [
    (0, 1500.00),   # заказ Ивана
    (1, 2300.50),   # заказ Марии
    (1, 890.25),    # второй заказ Марии
    (2, 450.00),    # заказ Алексея
]


def seed_users_and_orders() -> None:
    params = get_connection_params()

    with psycopg2.connect(**params) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE orders, users RESTART IDENTITY CASCADE")
            user_ids: list[int] = []

            print("=== INSERT users (параметры %s) ===")
            for name, age in USERS_DATA:
                cur.execute(
                    "INSERT INTO users (name, age) VALUES (%s, %s) RETURNING id",
                    (name, age),
                )
                user_id = cur.fetchone()[0]
                user_ids.append(user_id)
                print(f"  id={user_id}: {name}, age={age}")

            print("\n=== INSERT orders (параметры %s) ===")
            for user_index, amount in ORDERS_DATA:
                user_id = user_ids[user_index]
                cur.execute(
                    "INSERT INTO orders (user_id, amount) VALUES (%s, %s) RETURNING id",
                    (user_id, amount),
                )
                order_id = cur.fetchone()[0]
                print(f"  id={order_id}: user_id={user_id}, amount={amount}")

        # conn.__exit__ фиксирует транзакцию (COMMIT) при успехе

    print("\nТранзакция завершена (COMMIT).")


def show_counts() -> None:
    params = get_connection_params()
    with psycopg2.connect(**params) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM users")
            users_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM orders")
            orders_count = cur.fetchone()[0]

    print(f"В таблице users: {users_count} записей")
    print(f"В таблице orders: {orders_count} записей")


def main() -> None:
    print("ДЗ «Средний» — шаг 2: наполнение users и orders\n")
    seed_users_and_orders()
    show_counts()
    print("\nГотово. Следующий шаг: JOIN + SUM.")


if __name__ == "__main__":
    main()
