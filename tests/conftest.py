import os
import httpx
import pytest
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.main import create_app
from app.models.events import Event
from app.models.users import User

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "mongodb://localhost:27017/planner_test")
_mock_client = None


async def init_test_db():
    global _mock_client
    client = AsyncIOMotorClient(TEST_DATABASE_URL, serverSelectionTimeoutMS=800)
    try:
        await client.admin.command("ping")
        db = client.get_default_database()
    except Exception:
        from mongomock_motor import AsyncMongoMockClient
        if _mock_client is None:
            _mock_client = AsyncMongoMockClient()
        db = _mock_client["planner_test"]

    await init_beanie(database=db, document_models=[Event, User])
    return db


@pytest.fixture
async def default_client():
    await init_test_db()
    app = create_app()

    try:
        transport = httpx.ASGITransport(app=app)
        client_ctx = httpx.AsyncClient(transport=transport, base_url="http://app")
    except AttributeError:
        client_ctx = httpx.AsyncClient(app=app, base_url="http://app")

    async with client_ctx as client:
        yield client

    await Event.find_all().delete()
    await User.find_all().delete()
