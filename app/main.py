from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.config import APP_TITLE, APP_DESCRIPTION, APP_VERSION
from app.database.connection import init_db
from app.routes.events import event_router
from app.routes.users import user_router
from app.routes.web import web_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=APP_TITLE,
        description=APP_DESCRIPTION,
        version=APP_VERSION,
        lifespan=lifespan,
    )

    app.include_router(user_router, prefix="/user")
    app.include_router(event_router, prefix="/event")
    app.include_router(web_router, prefix="/ui")     # Jinja2 UI (ПЗ №10)

    @app.get("/")
    async def home():
        return RedirectResponse(url="/ui/events")

    return app


app = create_app()
