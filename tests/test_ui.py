"""Тесты веб-интерфейса Jinja2 (/ui/*)."""
import httpx
import pytest

from app.models.events import Event


@pytest.mark.asyncio
async def test_home_redirect_and_events_page(default_client: httpx.AsyncClient) -> None:
    redir = await default_client.get("/", follow_redirects=False)
    assert redir.status_code in (302, 307)
    assert redir.headers["location"] == "/ui/events"

    page = await default_client.get("/ui/events")
    assert page.status_code == 200
    assert "Planner" in page.text


@pytest.mark.asyncio
async def test_ui_event_crud_lifecycle(default_client: httpx.AsyncClient) -> None:
    form_data = {
        "title": "Событие через HTML-форму Jinja2",
        "location": "УУНиТ, ауд. 6-401",
        "description": "Тестирование отправки формы в ПЗ №11",
        "tags": "ui, jinja2, pytest",
        "image": "https://planner.ru/ui.png",
    }
    post_resp = await default_client.post("/ui/events", data=form_data, follow_redirects=False)
    assert post_resp.status_code == 303

    event = await Event.find_one(Event.title == "Событие через HTML-форму Jinja2")
    assert event is not None
    assert event.tags == ["ui", "jinja2", "pytest"]      # строка тегов разобрана в список

    detail = await default_client.get(f"/ui/events/{event.id}")
    assert detail.status_code == 200

    edit_resp = await default_client.post(
        f"/ui/events/{event.id}/edit",
        data={**form_data, "title": "Обновлённое UI событие"},
        follow_redirects=False,
    )
    assert edit_resp.status_code == 303
    updated = await Event.get(event.id)
    assert updated.title == "Обновлённое UI событие"

    del_resp = await default_client.post(f"/ui/events/{event.id}/delete", follow_redirects=False)
    assert del_resp.status_code == 303
    assert await Event.get(event.id) is None


@pytest.mark.asyncio
async def test_ui_signup_and_signin(default_client: httpx.AsyncClient) -> None:
    assert (await default_client.get("/ui/signup")).status_code == 200

    su = await default_client.post(
        "/ui/signup",
        data={"email": "uiuser@planner.ru", "password": "secret123"},
        follow_redirects=False,
    )
    assert su.status_code == 303

    dup = await default_client.post(
        "/ui/signup",
        data={"email": "uiuser@planner.ru", "password": "secret123"},
        follow_redirects=False,
    )
    assert dup.status_code == 409

    si = await default_client.post(
        "/ui/signin",
        data={"email": "uiuser@planner.ru", "password": "secret123"},
        follow_redirects=False,
    )
    assert si.status_code == 303

    bad = await default_client.post(
        "/ui/signin",
        data={"email": "uiuser@planner.ru", "password": "wrong"},
        follow_redirects=False,
    )
    assert bad.status_code == 401
