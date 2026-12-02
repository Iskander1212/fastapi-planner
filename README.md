# FastAPI Planner — ПЗ №11: автотесты API и интерфейса

Проект «Planner» (MongoDB + Beanie + FastAPI + Jinja2). В этой ветке
добавлены автоматические тесты на pytest и httpx.

## Состав

- `tests/conftest.py` — фикстуры: тестовая БД `planner_test`, `httpx.AsyncClient`
  с ASGITransport, очистка коллекций перед каждым тестом;
- `tests/test_login.py` — регистрация и вход пользователей, коды 409/401/404;
- `tests/test_routes.py` — CRUD REST API `/event`;
- `tests/test_ui.py` — страницы `/ui/*`, разбор HTML тегами, Post/Redirect/Get;
- `pytest.ini` — `asyncio_mode = auto`, `testpaths = tests`.

## Запуск тестов

```bash
pip install -r requirements.txt
pytest -v
pytest --cov=app --cov-report=term-missing
pytest --cov=app --cov-report=html     # отчёт в htmlcov/index.html
```

Результат прогона: 10 тестов пройдено, суммарное покрытие 94 %
(`app/config.py` 100 %, `app/models/*` 100 %, `app/routes/web.py` 90 %,
`app/routes/events.py` 94 %, `app/database/connection.py` 89 %).

## Приложение

Запуск: `python main.py` → http://127.0.0.1:8080/ui/events,
документация API — `/docs`.
