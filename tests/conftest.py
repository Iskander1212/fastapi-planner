"""Асинхронная фикстура тестового клиента и изолированная БД planner_test.

Клиент httpx обращается к приложению напрямую через ASGITransport — сервер
Uvicorn для тестов не поднимается. После каждого теста коллекции очищаются,
поэтому тесты не зависят от порядка запуска.
"""
import os

import httpx
import pytest
from beanie import init_beanie
from pymongo import AsyncMongoClient

from app.main import create_app
from app.models.events import Event
from app.models.users import User

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "mongodb://localhost:27017/planner_test")


@pytest.fixture
async def default_client():
    client = AsyncMongoClient(TEST_DATABASE_URL, serverSelectionTimeoutMS=2000)
    await init_beanie(
        database=client.get_default_database(),
        document_models=[Event, User],
    )

    app = create_app()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://app") as http_client:
        yield http_client

    await Event.find_all().delete()
    await User.find_all().delete()
    await client.close()
