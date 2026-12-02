# FastAPI Planner — контейнеризация (ПЗ №12)

Планировщик событий Planner: REST API на FastAPI, веб-интерфейс на Jinja2,
хранение данных в MongoDB через ODM Beanie. В этой ветке комплекс упакован
в Docker и разворачивается вместе с базой данных через Docker Compose.

## Состав

- `main.py` — точка входа Uvicorn (`0.0.0.0:8080`);
- `app/main.py` — фабрика `create_app()` и `lifespan`;
- `app/config.py` — параметры окружения (`DATABASE_URL`, `TEMPLATES_DIR`, `HOST`, `PORT`);
- `app/database/connection.py` — инициализация Beanie и класс `Database` (CRUD);
- `app/models/` — модели `Event`, `EventUpdate`, `EventForm`, `User`, `UserSignIn`;
- `app/routes/` — REST API (`/event`, `/user`) и веб-интерфейс (`/ui`);
- `app/templates/` — шаблоны Jinja2;
- `tests/` — 10 интеграционных тестов pytest (API и веб-интерфейс);
- `Dockerfile` — образ приложения `event-planner-api`;
- `docker-compose.yml` — службы `api` и `database`, том `data`;
- `.dockerignore` — что не попадает в образ;
- `.env.prod.example` — шаблон переменных окружения для Compose.

## Файлы контейнеризации

`Dockerfile` (базовый образ `python:3.10-slim`):

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt /app

RUN pip install --upgrade pip && pip install --no-cache-dir -r /app/requirements.txt

EXPOSE 8080

COPY ./ /app

CMD ["python", "main.py"]
```

`docker-compose.yml`:

```yaml
services:
  api:
    build: .
    image: event-planner-api:latest
    ports:
      - "8080:8080"
    env_file:
      - .env.prod
    depends_on:
      - database

  database:
    image: mongo:7
    ports:
      - "27017"
    volumes:
      - data:/data/db

volumes:
  data:
```

## Запуск в Docker

```bash
cp .env.prod.example .env.prod    # DATABASE_URL=mongodb://database:27017/planner
docker build -t event-planner-api .
docker compose up -d
docker ps
```

Приложение: http://localhost:8080/ui/events, документация API: http://localhost:8080/docs

Остановка:

```bash
docker compose down
```

## Проверка на сценариях

```bash
curl -s http://localhost:8080/event/ -H "accept: application/json"
curl -s -X POST http://localhost:8080/user/signup -H "Content-Type: application/json" \
     -d '{"email":"iskander@uust.ru","password":"strong_password1"}'
curl -s -X POST http://localhost:8080/event/new -H "Content-Type: application/json" \
     -d '{"title":"Развёртывание Planner в Docker Compose","image":"https://planner.ru/docker.png","description":"Связка event-planner-api и mongo:7","tags":["docker","fastapi"],"location":"Уфа, УУНиТ"}'
curl -s http://localhost:8080/event/ -H "accept: application/json"
```

Данные сохраняются в томе `data` и не теряются при перезапуске контейнеров.

## Тесты

```bash
pip install -r requirements.txt
pytest -q                                  # 10 passed
pytest --cov=app --cov-report=term-missing # покрытие 94 %
```
