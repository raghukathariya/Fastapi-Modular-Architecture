"""Permission repository interface - extends base with permission-specific methods."""
from abc import abstractmethod
from app.core.repositories.base_interface import BaseRepositoryInterface
from app.modules.permission.models import Permission


class PermissionRepositoryInterface(BaseRepositoryInterface):
    """Permission repository - base CRUD + get_by_module."""

    @abstractmethod
    async def get_by_module(self, module: str) -> Permission | None:
        """Get permission by module name."""
        ...
