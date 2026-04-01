"""Seed data for first login - creates admin user if no users exist."""
from app.config import settings
from app.core.logging import get_logger
from app.modules.user.models import User
from app.modules.user.repositories.mongo_user_repository import MongoUserRepository
from app.modules.user.schemas import UserCreate

logger = get_logger("app.core.seed")


async def seed_admin_user() -> None:
    """
    Create seed admin user if SEED_ADMIN_EMAIL and SEED_ADMIN_PASSWORD are set
    and no users exist. Enables first login after fresh deploy.
    """
    if not settings.seed_admin_email or not settings.seed_admin_password:
        return

    count = await User.find(User.deleted_at == None).count()  # noqa: E711
    if count > 0:
        logger.debug("Users exist, skipping seed")
        return

    repo = MongoUserRepository()
    user_create = UserCreate(
        user_name="admin",
        first_name="Admin",
        last_name="User",
        email=settings.seed_admin_email,
        password=settings.seed_admin_password,
    )
    await repo.create(user_create)
    logger.info("Seed admin user created", extra={"email": settings.seed_admin_email})
