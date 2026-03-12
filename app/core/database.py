"""PostgreSQL database connection (for Permission, Role modules)."""
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings
from app.core.db_exceptions import DatabaseError
from app.core.logging import get_logger

logger = get_logger("app.core.database")


engine = create_async_engine(
    settings.postgres_url,
    echo=settings.env == "development",
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


async def get_postgres_session():
    """Provide a transactional PostgreSQL session. Auto-commits on success, rollbacks on error."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError as e:
            await session.rollback()
            logger.error(
                "PostgreSQL transaction rollback",
                exc_info=True,
                extra={"error_type": type(e).__name__},
            )
            raise DatabaseError(
                "Database operation failed",
                internal_detail=str(e),
            ) from e
        except Exception as e:
            await session.rollback()
            logger.error("PostgreSQL session rollback", exc_info=True, extra={"error": str(e)})
            raise


async def init_postgres():
    """Verify PostgreSQL connection. Schema is managed by Alembic migrations."""
    async with engine.connect() as conn:
        await conn.run_sync(lambda c: c.execute(text("SELECT 1")))
