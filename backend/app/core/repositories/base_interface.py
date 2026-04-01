"""Base repository interface - common CRUD contract for all repositories."""
from abc import ABC, abstractmethod
from typing import Any


class BaseRepositoryInterface(ABC):
    """Abstract base interface with common repository methods."""

    @abstractmethod
    async def get_by_id(self, id: Any) -> Any | None:
        """Find entity by ID."""
        ...

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Any]:
        """Find all entities with pagination."""
        ...

    @abstractmethod
    async def create(self, data: Any) -> Any:
        """Create/save a new entity."""
        ...

    @abstractmethod
    async def update(self, entity: Any, data: Any) -> Any:
        """Update an existing entity."""
        ...

    @abstractmethod
    async def delete(self, entity: Any) -> None:
        """Delete (soft delete) an entity."""
        ...
