# FastAPI Planner — ПЗ №10: пользовательский интерфейс на Jinja2

Проект «Planner» (MongoDB + Beanie + FastAPI). В этой ветке добавлен
браузерный интерфейс на шаблонах Jinja2 поверх существующего REST API.

## Что добавлено

- `app/templates/base.html` — общий каркас страниц (меню, flash-сообщения);
- `app/templates/events.html` — список событий и форма создания;
- `app/templates/event_detail.html` — карточка события, редактирование и удаление;
- `app/templates/auth.html` — регистрация и вход пользователя;
- `app/routes/web.py` — маршруты UI (`/ui/events`, `/ui/signup`, `/ui/signin`);
- `app/config.py` — `TEMPLATES_DIR`, версия приложения, порт 8080;
- `app/main.py` — подключение `web_router` и редирект `/` → `/ui/events`.

## Маршруты интерфейса

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/ui/events` | список событий |
| POST | `/ui/events` | создание события |
| GET | `/ui/events/{id}` | карточка события |
| POST | `/ui/events/{id}/edit` | обновление события |
| POST | `/ui/events/{id}/delete` | удаление события |
| GET/POST | `/ui/signup` | регистрация |
| GET/POST | `/ui/signin` | вход |

После изменения данных выполняется редирект HTTP 303 (Post/Redirect/Get),
сообщение передаётся через параметр `?msg=`. Пароли в интерфейсе хранятся
в виде хеша SHA-256. Документация REST API — `/docs`.

## Запуск

```bash
python -m venv venv
source venv/Scripts/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
# MongoDB должна быть запущена на localhost:27017
python main.py                    # http://127.0.0.1:8080/ui/events
```
