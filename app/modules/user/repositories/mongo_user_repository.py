"""MongoDB implementation of UserRepositoryInterface."""
from datetime import datetime, timezone
from app.core.repositories.base_mongo_repository import BaseMongoRepository
from app.modules.user.models import User
from app.modules.user.repositories.interface import UserRepositoryInterface
from app.modules.user.schemas import UserCreate, UserUpdate
from app.core.security import get_password_hash


class MongoUserRepository(BaseMongoRepository, UserRepositoryInterface):
    """MongoDB implementation - base CRUD + get_by_email, get_by_username."""

    def __init__(self):
        super().__init__(User)

    async def get_by_email(self, email: str) -> User | None:
        return await User.find_one(
            User.email == email,
            User.deleted_at == None,  # noqa: E711
        )

    async def get_by_username(self, user_name: str) -> User | None:
        return await User.find_one(
            User.user_name == user_name,
            User.deleted_at == None,  # noqa: E711
        )

    async def create(self, data: UserCreate) -> User:
        """Override: hash password and set timestamps before create."""
        now = datetime.now(timezone.utc)
        create_data = data.model_dump(exclude={"password"})
        create_data["password"] = get_password_hash(data.password)
        create_data["created_at"] = now
        create_data["updated_at"] = now
        return await super().create(create_data)

    async def update(self, user: User, data: UserUpdate) -> User:
        """Override: hash password if present before update."""
        update_data = data.model_dump(exclude_unset=True)
        if "password" in update_data and update_data["password"]:
            update_data["password"] = get_password_hash(update_data["password"])
        return await super().update(user, update_data)
