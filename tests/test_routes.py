"""Тесты CRUD-маршрутов событий (/event/*)."""
import httpx
import pytest

from app.models.events import Event


@pytest.fixture
async def mock_event(default_client: httpx.AsyncClient) -> Event:
    new_event = Event(
        title="Тестовая защита ПЗ №11",
        image="https://planner.ru/pz11.png",
        description="Проверка CRUD-маршрутов комплекса API через pytest и httpx",
        tags=["fastapi", "pytest", "httpx"],
        location="Уфа, УУНиТ",
    )
    await Event.insert_one(new_event)
    return new_event


@pytest.mark.asyncio
async def test_get_events(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    response = await default_client.get("/event/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["_id"] == str(mock_event.id)


@pytest.mark.asyncio
async def test_get_single_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    response = await default_client.get(f"/event/{mock_event.id}")
    assert response.status_code == 200
    assert response.json()["title"] == mock_event.title


@pytest.mark.asyncio
async def test_post_event(default_client: httpx.AsyncClient) -> None:
    payload = {
        "title": "Митап по автотестам Python",
        "image": "https://planner.ru/test.png",
        "description": "Интеграционные тесты асинхронных сервисов",
        "tags": ["python", "testing"],
        "location": "Уфа, коворкинг",
    }
    response = await default_client.post("/event/new", json=payload)
    assert response.status_code == 200
    assert response.json() == {"message": "Событие успешно создано в MongoDB Искандера!"}

    all_resp = await default_client.get("/event/")
    assert len(all_resp.json()) == 1


@pytest.mark.asyncio
async def test_update_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    test_update_data = {"title": "Обновлённое название события ПЗ №11"}
    response = await default_client.put(f"/event/{mock_event.id}", json=test_update_data)
    assert response.status_code == 200
    assert response.json()["title"] == test_update_data["title"]


@pytest.mark.asyncio
async def test_delete_event(default_client: httpx.AsyncClient, mock_event: Event) -> None:
    response = await default_client.delete(f"/event/{mock_event.id}")
    assert response.status_code == 200
    assert response.json() == {"message": "Событие успешно удалено из MongoDB."}

    not_found = await default_client.get(f"/event/{mock_event.id}")
    assert not_found.status_code == 404
