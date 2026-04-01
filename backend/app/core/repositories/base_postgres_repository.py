"""Base PostgreSQL repository - common implementation for SQLAlchemy entities."""
from datetime import datetime, timezone
from typing import TypeVar, Type
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

from app.core.db_safety import clamp_pagination

T = TypeVar("T", bound=DeclarativeBase)


class BasePostgresRepository:
    """Base repository for PostgreSQL/SQLAlchemy entities with soft delete support."""

    def __init__(self, session: AsyncSession, model: Type[T]):
        self._session = session
        self._model = model

    async def get_by_id(self, id: int) -> T | None:
        """Find entity by ID (excludes soft-deleted)."""
        result = await self._session.execute(
            select(self._model).where(
                self._model.id == id,
                self._model.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        """Find all entities with pagination (excludes soft-deleted)."""
        skip, limit = clamp_pagination(skip, limit)
        result = await self._session.execute(
            select(self._model)
            .where(self._model.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, data: dict) -> T:
        """Create a new entity."""
        entity = self._model(**data)
        self._session.add(entity)
        await self._session.flush()
        await self._session.refresh(entity)
        return entity

    async def update(self, entity: T, data: dict) -> T:
        """Update an existing entity."""
        for key, value in data.items():
            if value is not None:
                setattr(entity, key, value)
        await self._session.flush()
        await self._session.refresh(entity)
        return entity

    async def delete(self, entity: T) -> None:
        """Soft delete an entity."""
        entity.deleted_at = datetime.now(timezone.utc)
        await self._session.flush()
