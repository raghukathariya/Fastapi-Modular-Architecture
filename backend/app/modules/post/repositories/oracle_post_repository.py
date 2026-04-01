"""Oracle implementation of PostRepositoryInterface."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.repositories.base_oracle_repository import BaseOracleRepository
from app.modules.post.models import Post
from app.modules.post.repositories.interface import PostRepositoryInterface


class OraclePostRepository(BaseOracleRepository, PostRepositoryInterface):
    """Oracle implementation - base CRUD + get_by_title."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Post)

    async def get_by_title(self, title: str) -> Post | None:
        result = await self._session.execute(
            select(Post).where(
                Post.title == title,
                Post.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()
