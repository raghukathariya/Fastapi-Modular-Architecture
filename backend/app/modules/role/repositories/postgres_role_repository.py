"""PostgreSQL implementation of RoleRepositoryInterface."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.repositories.base_postgres_repository import BasePostgresRepository
from app.modules.role.models import Role
from app.modules.role.repositories.interface import RoleRepositoryInterface


class PostgresRoleRepository(BasePostgresRepository, RoleRepositoryInterface):
    """PostgreSQL implementation - base CRUD + get_by_short_code."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Role)

    async def get_by_short_code(self, short_code: str) -> Role | None:
        result = await self._session.execute(
            select(Role).where(
                Role.short_code == short_code,
                Role.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()
