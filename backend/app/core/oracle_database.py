"""Oracle database connection (for Post module)."""
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings
from app.core.db_exceptions import DatabaseError
from app.core.logging import get_logger

logger = get_logger("app.core.oracle_database")


oracle_engine = create_async_engine(
    settings.oracle_url,
    echo=settings.env == "development",
)

OracleAsyncSessionLocal = async_sessionmaker(
    oracle_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class OracleBase(DeclarativeBase):
    pass


async def get_oracle_session():
    """Provide a transactional Oracle session. Auto-commits on success, rollbacks on error."""
    async with OracleAsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError as e:
            await session.rollback()
            logger.error(
                "Oracle transaction rollback",
                exc_info=True,
                extra={"error_type": type(e).__name__},
            )
            raise DatabaseError(
                "Database operation failed",
                internal_detail=str(e),
            ) from e
        except Exception as e:
            await session.rollback()
            logger.error("Oracle session rollback", exc_info=True, extra={"error": str(e)})
            raise


async def init_oracle():
    """Verify Oracle connection."""
    async with oracle_engine.connect() as conn:
        await conn.run_sync(lambda c: c.execute(text("SELECT 1 FROM DUAL")))
