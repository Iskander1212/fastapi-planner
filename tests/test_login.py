"""Тесты маршрутов пользователей (/user/*)."""
import httpx
import pytest


@pytest.mark.asyncio
async def test_sign_new_user(default_client: httpx.AsyncClient) -> None:
    payload = {"email": "testuser@planner.ru", "password": "testpassword123"}
    response = await default_client.post("/user/signup", json=payload)
    assert response.status_code == 200
    assert response.json() == {"message": "Пользователь Искандера зарегистрирован!"}

    dup = await default_client.post("/user/signup", json=payload)
    assert dup.status_code == 409


@pytest.mark.asyncio
async def test_sign_user_in(default_client: httpx.AsyncClient) -> None:
    payload = {"email": "login@planner.ru", "password": "testpassword123"}
    await default_client.post("/user/signup", json=payload)

    ok = await default_client.post("/user/signin", json=payload)
    assert ok.status_code == 200
    assert ok.json() == {"message": "Вход выполнен успешно!"}

    bad_pw = await default_client.post(
        "/user/signin", json={"email": "login@planner.ru", "password": "wrong"}
    )
    assert bad_pw.status_code == 401

    missing = await default_client.post(
        "/user/signin", json={"email": "nobody@planner.ru", "password": "123"}
    )
    assert missing.status_code == 404
