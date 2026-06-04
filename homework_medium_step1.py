"""
ДЗ — уровень «Средний», шаг 1.
Создание связанных таблиц users и orders в схеме public.
"""

from db_driver import PostgresDriver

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


def recreate_tables_for_homework(db: PostgresDriver) -> None:
    """
    Пересоздаёт таблицы под схему ДЗ.
    Старая таблица users (с email из базового уровня) удаляется.
    """
    db.execute("DROP TABLE IF EXISTS orders CASCADE;")
    db.execute("DROP TABLE IF EXISTS users CASCADE;")
    db.execute(CREATE_USERS)
    db.execute(CREATE_ORDERS)
    print("Таблицы public.users и public.orders созданы.")


def show_tables(db: PostgresDriver) -> None:
    rows = db.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
          AND table_name IN ('users', 'orders')
        ORDER BY table_name
        """,
        fetch=True,
    )
    print("\nПроверка (таблицы в public):")
    for row in rows:
        print(f"  - {row['table_name']}")


def main() -> None:
    print("ДЗ «Средний» — шаг 1: таблицы users и orders\n")
    with PostgresDriver() as db:
        recreate_tables_for_homework(db)
        show_tables(db)
    print("\nГотово. Следующий шаг: наполнение данными и JOIN + SUM.")


if __name__ == "__main__":
    main()
