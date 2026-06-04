"""
Пример использования postgres_driver.py (ДЗ «Средний», опционально *).

Перед запуском:
  1. Настройте .env (см. .envExample)
  2. pip install -r requirements.txt
  3. python main.py
"""

import psycopg2

from postgres_driver import PostgresDriver


def print_totals(totals: list[dict]) -> None:
    print("\nСумма заказов по пользователям (JOIN + SUM):\n")
    print(f"{'id':<4} {'name':<12} {'age':<5} {'total_amount':>14}")
    print("-" * 40)
    for row in totals:
        print(
            f"{row['id']:<4} {row['name']:<12} {row['age']:<5} "
            f"{float(row['total_amount']):>14.2f}"
        )


def main() -> None:
    print("Пример проекта с postgres_driver.PostgresDriver\n")

    try:
        with PostgresDriver() as db:
            db.create_tables(recreate=True)

            ivan_id = db.add_user("Иван", 25)
            maria_id = db.add_user("Мария", 31)
            alex_id = db.add_user("Алексей", 22)
            db.add_user("Елена", 28)

            db.add_order(ivan_id, 1500.00)
            db.add_order(maria_id, 2300.50)
            db.add_order(maria_id, 890.25)
            db.add_order(alex_id, 450.00)

            print("Добавлены пользователи и заказы.")
            print_totals(db.get_user_totals())

        print("\nГотово. Соединение закрыто.")

    except psycopg2.Error as e:
        print(f"Ошибка PostgreSQL: {e.pgerror or e}")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
