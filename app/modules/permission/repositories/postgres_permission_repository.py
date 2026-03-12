"""PostgreSQL implementation of PermissionRepositoryInterface."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.repositories.base_postgres_repository import BasePostgresRepository
from app.modules.permission.models import Permission
from app.modules.permission.repositories.interface import PermissionRepositoryInterface


class PostgresPermissionRepository(BasePostgresRepository, PermissionRepositoryInterface):
    """PostgreSQL implementation - base CRUD + get_by_module."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Permission)

    async def get_by_module(self, module: str) -> Permission | None:
        result = await self._session.execute(
            select(Permission).where(
                Permission.module == module,
                Permission.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()
