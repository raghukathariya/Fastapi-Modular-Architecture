"""MongoDB database connection (for User module)."""
from contextlib import asynccontextmanager
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.config import settings
from app.core.db_exceptions import DatabaseError
from app.core.logging import get_logger
from app.modules.user.models import User
from app.modules.common.models import Upload

logger = get_logger("app.core.mongodb")

_client: AsyncIOMotorClient | None = None


async def init_mongodb():
    """Initialize MongoDB and Beanie document models."""
    global _client
    _client = AsyncIOMotorClient(settings.mongodb_url)
    database = _client[settings.mongodb_db]
    await init_beanie(database=database, document_models=[User, Upload])


def get_mongo_client() -> AsyncIOMotorClient:
    """Get MongoDB client (for transactions). Must call after init_mongodb()."""
    if _client is None:
        raise RuntimeError("MongoDB not initialized")
    return _client


@asynccontextmanager
async def mongo_transaction():
    """
    Context manager for MongoDB multi-document transactions.
    Use for operations that must be atomic across multiple documents.

    Example:
        async with mongo_transaction() as session:
            await doc1.insert(session=session)
            await doc2.update(update, session=session)
    """
    client = get_mongo_client()
    try:
        async with await client.start_session() as session:
            async with session.start_transaction():
                yield session
    except Exception as e:
        logger.error(
            "MongoDB transaction aborted",
            exc_info=True,
            extra={"error_type": type(e).__name__},
        )
        raise DatabaseError(
            "Database operation failed",
            internal_detail=str(e),
        ) from e
