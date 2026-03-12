"""User repository interface - extends base with user-specific methods."""
from abc import abstractmethod
from app.core.repositories.base_interface import BaseRepositoryInterface
from app.modules.user.models import User
from app.modules.user.schemas import UserCreate, UserUpdate


class UserRepositoryInterface(BaseRepositoryInterface):
    """User repository - base CRUD + get_by_email, get_by_username."""

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        ...

    @abstractmethod
    async def get_by_username(self, user_name: str) -> User | None:
        """Get user by username."""
        ...
