"""Role repository interface - extends base with role-specific methods."""
from abc import abstractmethod
from app.core.repositories.base_interface import BaseRepositoryInterface
from app.modules.role.models import Role


class RoleRepositoryInterface(BaseRepositoryInterface):
    """Role repository - base CRUD + get_by_short_code."""

    @abstractmethod
    async def get_by_short_code(self, short_code: str) -> Role | None:
        """Get role by short code."""
        ...
