"""Маршруты пользовательского интерфейса на Jinja2 (ПЗ №10).

Все страницы рендерятся шаблонами из app/templates; после изменения данных
в MongoDB выполняется перенаправление HTTP 303 (Post/Redirect/Get), чтобы
обновление страницы не повторяло отправку формы.
"""
import hashlib

from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.config import TEMPLATES_DIR
from app.database.connection import Database
from app.models.events import Event, EventForm, EventUpdate
from app.models.users import User

web_router = APIRouter(tags=["UI (Jinja2)"])
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

event_database = Database(Event)
user_database = Database(User)

FLASH_MESSAGES = {
    "created": ("success", "Событие успешно создано в MongoDB!"),
    "updated": ("info", "Событие успешно обновлено!"),
    "deleted": ("warning", "Событие успешно удалено из MongoDB."),
    "signed_up": ("success", "Пользователь зарегистрирован! Теперь можно войти."),
    "signed_in": ("success", "Вход выполнен успешно! Добро пожаловать в Planner."),
}


def hash_pw(raw: str) -> str:
    """Учебный хеш пароля: в браузерном UI пароль не хранится открытым текстом."""
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def render_template(request: Request, name: str, context: dict, status_code: int = 200):
    full_context = {"request": request, **context}
    return templates.TemplateResponse(
        request=request, name=name, context=full_context, status_code=status_code
    )


@web_router.get("/events", response_class=HTMLResponse)
async def ui_list_events(request: Request, msg: str = ""):
    events = await event_database.get_all()
    return render_template(
        request,
        "events.html",
        {"events": events, "flash": FLASH_MESSAGES.get(msg), "active_page": "events"},
    )


@web_router.post("/events", response_class=HTMLResponse)
async def ui_create_event(form_data: EventForm = Depends(EventForm.as_form)):
    new_event = Event(**form_data.model_dump())
    await event_database.save(new_event)
    return RedirectResponse(url="/ui/events?msg=created",
                            status_code=status.HTTP_303_SEE_OTHER)


@web_router.get("/events/{id}", response_class=HTMLResponse)
async def ui_event_detail(request: Request, id: PydanticObjectId, msg: str = ""):
    event = await event_database.get(id)
    if not event:
        raise HTTPException(status_code=404, detail="Событие не найдено.")
    return render_template(
        request,
        "event_detail.html",
        {"event": event, "flash": FLASH_MESSAGES.get(msg), "active_page": "events"},
    )


@web_router.post("/events/{id}/edit", response_class=HTMLResponse)
async def ui_update_event(id: PydanticObjectId,
                          form_data: EventForm = Depends(EventForm.as_form)):
    updated = await event_database.update(id, EventUpdate(**form_data.model_dump()))
    if not updated:
        raise HTTPException(status_code=404, detail="Событие не найдено.")
    return RedirectResponse(url=f"/ui/events/{id}?msg=updated",
                            status_code=status.HTTP_303_SEE_OTHER)


@web_router.post("/events/{id}/delete", response_class=HTMLResponse)
async def ui_delete_event(id: PydanticObjectId):
    if not await event_database.delete(id):
        raise HTTPException(status_code=404, detail="Событие не найдено.")
    return RedirectResponse(url="/ui/events?msg=deleted",
                            status_code=status.HTTP_303_SEE_OTHER)


@web_router.get("/signup", response_class=HTMLResponse)
async def ui_signup_page(request: Request):
    return render_template(request, "auth.html",
                           {"mode": "signup", "active_page": "signup"})


@web_router.post("/signup", response_class=HTMLResponse)
async def ui_signup_submit(request: Request, email: str = Form(...),
                           password: str = Form(...)):
    existing = await User.find_one(User.email == email.strip())
    if existing:
        return render_template(
            request, "auth.html",
            {"mode": "signup", "active_page": "signup", "email": email,
             "error": "Пользователь с таким email уже существует!"},
            status_code=409,
        )
    try:
        new_user = User(email=email.strip(), password=hash_pw(password), events=[])
    except ValidationError:
        return render_template(
            request, "auth.html",
            {"mode": "signup", "active_page": "signup", "email": email,
             "error": "Введите корректный адрес электронной почты!"},
            status_code=422,
        )
    await user_database.save(new_user)
    return RedirectResponse(url="/ui/signin?msg=signed_up",
                            status_code=status.HTTP_303_SEE_OTHER)


@web_router.get("/signin", response_class=HTMLResponse)
async def ui_signin_page(request: Request, msg: str = ""):
    return render_template(
        request, "auth.html",
        {"mode": "signin", "active_page": "signin", "flash": FLASH_MESSAGES.get(msg)},
    )


@web_router.post("/signin", response_class=HTMLResponse)
async def ui_signin_submit(request: Request, email: str = Form(...),
                           password: str = Form(...)):
    user_exist = await User.find_one(User.email == email.strip())
    if not user_exist:
        return render_template(
            request, "auth.html",
            {"mode": "signin", "active_page": "signin", "email": email,
             "error": "Пользователь не найден."},
            status_code=404,
        )
    if user_exist.password != hash_pw(password):
        return render_template(
            request, "auth.html",
            {"mode": "signin", "active_page": "signin", "email": email,
             "error": "Неверный пароль!"},
            status_code=401,
        )
    return RedirectResponse(url="/ui/events?msg=signed_in",
                            status_code=status.HTTP_303_SEE_OTHER)
