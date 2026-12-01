from beanie import init_beanie, PydanticObjectId
from pydantic import BaseModel
from typing import Any, List

from app.config import DATABASE_URL
from app.models.events import Event
from app.models.users import User


async def init_db():
    """Connect to MongoDB and initialise Beanie with all document models.

    Uses Beanie's connection_string form: the URL comes from config
    (environment variable DATABASE_URL), so this module does not need
    to know how the client is constructed.
    """
    await init_beanie(
        connection_string=DATABASE_URL,
        document_models=[Event, User],
    )


class Database:
    """Generic async CRUD wrapper for a Beanie document model."""

    def __init__(self, model):
        self.model = model

    async def save(self, document) -> None:
        await document.create()

    async def get(self, id: PydanticObjectId) -> Any:
        doc = await self.model.get(id)
        return doc if doc else False

    async def get_all(self) -> List[Any]:
        return await self.model.find_all().to_list()

    async def update(self, id: PydanticObjectId, body: BaseModel) -> Any:
        # Pydantic v2: model_dump(); fallback for v1: dict()
        if hasattr(body, "model_dump"):
            des_body = body.model_dump()
        else:
            des_body = body.dict()
        des_body = {k: v for k, v in des_body.items() if v is not None}
        update_query = {"$set": {field: value for field, value in des_body.items()}}
        doc = await self.get(id)
        if not doc:
            return False
        await doc.update(update_query)
        return doc

    async def delete(self, id: PydanticObjectId) -> bool:
        doc = await self.get(id)
        if not doc:
            return False
        await doc.delete()
        return True
