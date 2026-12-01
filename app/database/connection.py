import asyncio
from typing import Any, List
from beanie import init_beanie, PydanticObjectId
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel

from app.config import DATABASE_URL
from app.models.events import Event
from app.models.users import User


async def init_db() -> None:
    """Connect to MongoDB (with startup retries for Docker Compose) and init Beanie."""
    for attempt in range(10):
        try:
            client = AsyncIOMotorClient(DATABASE_URL, serverSelectionTimeoutMS=2000)
            await client.admin.command("ping")
            await init_beanie(
                database=client.get_default_database(),
                document_models=[Event, User],
            )
            return
        except Exception:
            if attempt == 9:
                raise
            await asyncio.sleep(1)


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
        des_body = body.model_dump() if hasattr(body, "model_dump") else body.dict()
        des_body = {k: v for k, v in des_body.items() if v is not None}
        doc = await self.get(id)
        if not doc:
            return False
        if des_body:
            await doc.update({"$set": des_body})
        return await self.get(id)

    async def delete(self, id: PydanticObjectId) -> bool:
        doc = await self.get(id)
        if not doc:
            return False
        await doc.delete()
        return True
