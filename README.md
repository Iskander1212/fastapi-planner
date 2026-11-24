# FastAPI Planner (MongoDB + Beanie)

Component-based application structure (Practical Work No. 9):

- `main.py` — Uvicorn entry point
- `app/main.py` — `create_app()` factory and `lifespan`
- `app/config.py` — environment settings (`DATABASE_URL`, `HOST`, `PORT`)
- `app/database/connection.py` — Beanie initialization & generic `Database` CRUD
- `app/models/` — `Event` and `User` document schemas
- `app/routes/` — `/event` and `/user` routers
