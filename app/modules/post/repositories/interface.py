"""Post repository interface - extends base with post-specific methods."""
from abc import abstractmethod

from app.core.repositories.base_interface import BaseRepositoryInterface
from app.modules.post.models import Post


class PostRepositoryInterface(BaseRepositoryInterface):
    """Post repository - base CRUD + get_by_title."""

    @abstractmethod
    async def get_by_title(self, title: str) -> Post | None:
        """Get post by title."""
        ...
