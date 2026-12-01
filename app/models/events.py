from beanie import Document
from fastapi import Form
from pydantic import BaseModel
from typing import Optional, List


class Event(Document):
    title: str
    image: str
    description: str
    tags: List[str]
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
    title: str
    image: str
    description: str
    tags: List[str]
    location: str

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        location: str = Form(...),
        description: str = Form(...),
        tags: str = Form(""),
        image: str = Form("https://placehold.co/600x320/0d6efd/ffffff?text=Planner+Event"),
    ) -> "EventForm":
        parsed_tags = [t.strip() for t in tags.split(",") if t.strip()]
        clean_image = image.strip() or "https://placehold.co/600x320/0d6efd/ffffff?text=Planner+Event"
        return cls(
            title=title.strip(),
            image=clean_image,
            description=description.strip(),
            tags=parsed_tags,
            location=location.strip(),
        )
