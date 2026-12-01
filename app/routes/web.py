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
templates = Jinja2Templates(directory=TEMPLATES_DIR)

event_database = Database(Event)
user_database = Database(User)

FLASH_MESSAGES = {
    "created": ("success", "Событие успешно создано в MongoDB Искандера!"),
    "updated": ("info", "Событие успешно обновлено!"),
    "deleted": ("warning", "Событие успешно удалено из MongoDB."),
    "signed_up": ("success", "Пользователь Искандера зарегистрирован! Теперь можно войти."),
    "signed_in": ("success", "Вход выполнен успешно! Добро пожаловать в Planner."),
}


def render_template(request: Request, name: str, context: dict, status_code: int = 200):
    full_context = {"request": request, **context}
    try:
        return templates.TemplateResponse(
            request=request,
            name=name,
            context=full_context,
            status_code=status_code,
        )
    except TypeError:
        return templates.TemplateResponse(name, full_context, status_code=status_code)


@web_router.get("/ui/events", response_class=HTMLResponse)
async def ui_list_events(request: Request, msg: str = ""):
    events = await event_database.get_all()
    flash = FLASH_MESSAGES.get(msg)
    return render_template(
        request,
        "events.html",
        {
            "events": events,
            "flash": flash,
            "active_page": "events",
        },
    )


@web_router.post("/ui/events", response_class=HTMLResponse)
async def ui_create_event(form_data: EventForm = Depends(EventForm.as_form)):
    payload = form_data.model_dump() if hasattr(form_data, "model_dump") else form_data.dict()
    new_event = Event(**payload)
    await event_database.save(new_event)
    return RedirectResponse(url="/ui/events?msg=created", status_code=status.HTTP_303_SEE_OTHER)


@web_router.get("/ui/events/{id}", response_class=HTMLResponse)
async def ui_event_detail(request: Request, id: PydanticObjectId, msg: str = ""):
    event = await event_database.get(id)
    if not event:
        raise HTTPException(status_code=404, detail="Событие не найдено.")
    flash = FLASH_MESSAGES.get(msg)
    return render_template(
        request,
        "event_detail.html",
        {
            "event": event,
            "flash": flash,
            "active_page": "events",
        },
    )


@web_router.post("/ui/events/{id}/edit", response_class=HTMLResponse)
async def ui_update_event(
    id: PydanticObjectId,
    form_data: EventForm = Depends(EventForm.as_form),
):
    payload = form_data.model_dump() if hasattr(form_data, "model_dump") else form_data.dict()
    updated = await event_database.update(id, EventUpdate(**payload))
    if not updated:
        raise HTTPException(status_code=404, detail="Событие не найдено.")
    return RedirectResponse(
        url=f"/ui/events/{id}?msg=updated",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@web_router.post("/ui/events/{id}/delete", response_class=HTMLResponse)
async def ui_delete_event(id: PydanticObjectId):
    deleted = await event_database.delete(id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Событие не найдено.")
    return RedirectResponse(url="/ui/events?msg=deleted", status_code=status.HTTP_303_SEE_OTHER)


@web_router.get("/ui/signup", response_class=HTMLResponse)
async def ui_signup_page(request: Request):
    return render_template(
        request,
        "auth.html",
        {"mode": "signup", "active_page": "signup"},
    )


@web_router.post("/ui/signup", response_class=HTMLResponse)
async def ui_signup_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    existing = await User.find_one(User.email == email.strip())
    if existing:
        return render_template(
            request,
            "auth.html",
            {
                "mode": "signup",
                "active_page": "signup",
                "error": "Пользователь с таким email уже существует!",
                "email": email,
            },
            status_code=409,
        )
    try:
        new_user = User(email=email.strip(), password=password, events=[])
    except ValidationError:
        return render_template(
            request,
            "auth.html",
            {
                "mode": "signup",
                "active_page": "signup",
                "error": "Введите корректный адрес электронной почты!",
                "email": email,
            },
            status_code=422,
        )
    await user_database.save(new_user)
    return RedirectResponse(url="/ui/signin?msg=signed_up", status_code=status.HTTP_303_SEE_OTHER)


@web_router.get("/ui/signin", response_class=HTMLResponse)
async def ui_signin_page(request: Request, msg: str = ""):
    flash = FLASH_MESSAGES.get(msg)
    return render_template(
        request,
        "auth.html",
        {"mode": "signin", "active_page": "signin", "flash": flash},
    )


@web_router.post("/ui/signin", response_class=HTMLResponse)
async def ui_signin_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    user_exist = await User.find_one(User.email == email.strip())
    if not user_exist:
        return render_template(
            request,
            "auth.html",
            {
                "mode": "signin",
                "active_page": "signin",
                "error": "Пользователь не найден.",
                "email": email,
            },
            status_code=404,
        )
    if user_exist.password != password:
        return render_template(
            request,
            "auth.html",
            {
                "mode": "signin",
                "active_page": "signin",
                "error": "Неверный пароль!",
                "email": email,
            },
            status_code=401,
        )
    return RedirectResponse(url="/ui/events?msg=signed_in", status_code=status.HTTP_303_SEE_OTHER)
