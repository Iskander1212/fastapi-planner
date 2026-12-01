import pytest
import httpx
from app.models.events import Event


@pytest.mark.asyncio
async def test_home_redirect_and_events_page(default_client: httpx.AsyncClient) -> None:
    redir = await default_client.get("/", follow_redirects=False)
    assert redir.status_code in (302, 307)
    assert redir.headers["location"] == "/ui/events"

    page = await default_client.get("/ui/events")
    assert page.status_code == 200
    assert "Planner Искандера" in page.text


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

    ev = await Event.find_one(Event.title == "Событие через HTML-форму Jinja2")
    assert ev is not None

    detail = await default_client.get(f"/ui/events/{ev.id}")
    assert detail.status_code == 200

    edit_resp = await default_client.post(
        f"/ui/events/{ev.id}/edit",
        data={**form_data, "title": "Обновлённое UI событие"},
        follow_redirects=False,
    )
    assert edit_resp.status_code == 303

    del_resp = await default_client.post(f"/ui/events/{ev.id}/delete", follow_redirects=False)
    assert del_resp.status_code == 303


@pytest.mark.asyncio
async def test_ui_signup_and_signin(default_client: httpx.AsyncClient) -> None:
    get_su = await default_client.get("/ui/signup")
    assert get_su.status_code == 200

    su_resp = await default_client.post(
        "/ui/signup",
        data={"email": "uiuser@planner.ru", "password": "secret123"},
        follow_redirects=False,
    )
    assert su_resp.status_code == 303

    si_resp = await default_client.post(
        "/ui/signin",
        data={"email": "uiuser@planner.ru", "password": "secret123"},
        follow_redirects=False,
    )
    assert si_resp.status_code == 303
