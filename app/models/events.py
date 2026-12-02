"""Модель события и схема HTML-формы (ПЗ №10)."""
from typing import List, Optional

from beanie import Document
from fastapi import Form
from pydantic import BaseModel

DEFAULT_IMAGE = "https://placehold.co/600x320/0d6efd/ffffff?text=Planner+Event"


class Event(Document):
    title: str
    image: str = DEFAULT_IMAGE
    description: str
    tags: List[str] = []
    location: str

    class Settings:
        name = "events"


class EventUpdate(BaseModel):
    title: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    location: Optional[str] = None


class EventForm(BaseModel):
    """Форма создания и редактирования события.

    Метод as_form() принимает данные POST-формы (fastapi.Form) и разбирает
    строку тегов «a, b, c» в список.
    """

    title: str
    image: str = DEFAULT_IMAGE
    description: str
    tags: List[str] = []
    location: str

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        location: str = Form(...),
        description: str = Form(...),
        tags: str = Form(""),
        image: str = Form(DEFAULT_IMAGE),
    ) -> "EventForm":
        parsed_tags = [t.strip() for t in tags.split(",") if t.strip()]
        clean_image = image.strip() or DEFAULT_IMAGE
        return cls(
            title=title.strip(),
            image=clean_image,
            description=description.strip(),
            tags=parsed_tags,
            location=location.strip(),
        )
