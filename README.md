# Урок VPc06 — PostgreSQL + Python (уровень «Средний»)

Проект: подключение к PostgreSQL, таблицы `users` / `orders`, JOIN + SUM, драйвер `postgres_driver.py`.

## Требования

- Python 3.10+
- PostgreSQL (локально, порт 5432)
- База данных `test_db` (создать в pgAdmin или SQL: `CREATE DATABASE test_db;`)

## Установка

```bash
# 1. Перейти в папку проекта
cd Урок_VPc06

# 2. Виртуальное окружение
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# 3. Зависимости
pip install -r requirements.txt

# 4. Настройка окружения
cp .env.example .env
# Отредактируйте .env: укажите DB_USER и DB_PASSWORD
```

## Запуск

### Основной пример (main.py + postgres_driver)

```bash
python main.py
```

Создаёт таблицы, добавляет пользователей и заказы, выводит суммы заказов (JOIN + SUM).

### Домашнее задание по шагам

```bash
python homework_medium_step1.py   # создание таблиц
python homework_medium_step2.py   # вставка данных (%s, транзакция)
python homework_medium_step3.py   # JOIN + SUM + GROUP BY
python homework_medium_step4.py   # обработка psycopg2.Error, закрытие conn
```

## Структура проекта

```
├── main.py                  # пример использования postgres_driver
├── postgres_driver.py       # драйвер (create_tables, add_user, add_order, get_user_totals)
├── requirements.txt
├── .env.example             # шаблон переменных (без пароля)
├── homework_medium_step1.py … step4.py
├── sql/                     # SQL-скрипты
├── db_driver/               # универсальный CRUD-модуль
└── screenshots/             # скриншоты для отчёта
```

## Переменные окружения (.env)

| Переменная    | Описание        |
|---------------|-----------------|
| DB_HOST       | Хост PostgreSQL |
| DB_PORT       | Порт            |
| DB_NAME       | Имя базы        |
| DB_USER       | Пользователь    |
| DB_PASSWORD   | Пароль          |

Файл `.env` не передавать в git — только `.env.example`.

## Критерии зачёта (средний)

- Таблицы `users`, `orders`, связь с `ON DELETE CASCADE`
- ≥3 пользователя, ≥2 заказа у разных пользователей
- Запрос JOIN + SUM + GROUP BY, сортировка по сумме DESC
- Обработка `psycopg2.Error`, соединение закрывается

## Автор

Урок VPc06
