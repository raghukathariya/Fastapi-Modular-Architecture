"""Base MongoDB repository - common implementation for Beanie documents."""
from datetime import datetime, timezone
from typing import TypeVar, Type
from beanie import Document

from app.core.db_safety import clamp_pagination

T = TypeVar("T", bound=Document)


class BaseMongoRepository:
    """Base repository for MongoDB/Beanie documents with soft delete support."""

    def __init__(self, model: Type[T]):
        self._model = model

    async def get_by_id(self, id: str) -> T | None:
        """Find entity by ID (excludes soft-deleted)."""
        entity = await self._model.get(id)
        if entity is None or entity.deleted_at is not None:
            return None
        return entity

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        """Find all entities with pagination (excludes soft-deleted)."""
        skip, limit = clamp_pagination(skip, limit)
        return await self._model.find(
            self._model.deleted_at == None  # noqa: E711
        ).skip(skip).limit(limit).to_list()

    async def create(self, data: dict) -> T:
        """Create a new entity."""
        entity = self._model(**data)
        await entity.insert()
        return entity

    async def update(self, entity: T, data: dict) -> T:
        """Update an existing entity."""
        if "updated_at" not in data:
            data["updated_at"] = datetime.now(timezone.utc)
        await entity.update({"$set": data})
        await entity.sync()
        return entity

    async def delete(self, entity: T) -> None:
        """Soft delete an entity."""
        entity.deleted_at = datetime.now(timezone.utc)
        await entity.save()
