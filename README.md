# FastAPI Planner — Jinja2 Web UI & MongoDB

Practical Work No. 10: User Interface (UI) built with Jinja2 templates on top of the component-based FastAPI + Beanie/MongoDB architecture.

## Structure

- `main.py` — Uvicorn entry point (`http://127.0.0.1:8080`)
- `app/main.py` — `create_app()` factory and `lifespan`
- `app/config.py` — environment settings (`DATABASE_URL`, `TEMPLATES_DIR`, `HOST`, `PORT`)
- `app/database/connection.py` — Beanie initialization & generic `Database` CRUD
- `app/models/` — `Event`, `EventUpdate`, `EventForm` (`as_form`), `User`, `UserSignIn`
- `app/routes/web.py` — Jinja2 HTML UI routes (`/ui/events`, `/ui/events/{id}`, `/ui/signup`, `/ui/signin`)
- `app/routes/events.py`, `app/routes/users.py` — JSON REST API (`/event`, `/user`)
- `app/templates/` — Jinja2 templates (`base.html`, `events.html`, `event_detail.html`, `auth.html`)
