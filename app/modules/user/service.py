"""User service - business logic."""
from app.modules.user.models import User
from app.modules.user.repositories.interface import UserRepositoryInterface
from app.modules.user.schemas import UserCreate, UserUpdate


class UserService:
    """User service with repository injected for testability."""

    def __init__(self, repository: UserRepositoryInterface):
        self._repository = repository

    async def create(self, data: UserCreate) -> User:
        return await self._repository.create(data)

    async def get_by_id(self, user_id: str) -> User | None:
        return await self._repository.get_by_id(user_id)

    async def get_by_email(self, email: str) -> User | None:
        return await self._repository.get_by_email(email)

    async def get_by_username(self, user_name: str) -> User | None:
        return await self._repository.get_by_username(user_name)

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self._repository.get_all(skip=skip, limit=limit)

    async def update(self, user: User, data: UserUpdate) -> User:
        return await self._repository.update(user, data)

    async def delete(self, user: User) -> None:
        await self._repository.delete(user)
