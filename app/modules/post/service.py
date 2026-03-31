"""Post service - business logic."""
from app.modules.post.models import Post
from app.modules.post.repositories.interface import PostRepositoryInterface
from app.modules.post.schemas import PostCreate, PostUpdate


class PostService:
    """Post service with repository injected for testability."""

    def __init__(self, repository: PostRepositoryInterface):
        self._repository = repository

    async def get_by_id(self, id: int) -> Post | None:
        return await self._repository.get_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Post]:
        return await self._repository.get_all(skip=skip, limit=limit)

    async def create(self, data: PostCreate) -> Post:
        existing = await self._repository.get_by_title(data.title)
        if existing:
            raise ValueError("Post title already exists")
        return await self._repository.create(data.model_dump())

    async def update(self, post: Post, data: PostUpdate) -> Post:
        update_data = data.model_dump(exclude_unset=True)
        if "title" in update_data and update_data["title"]:
            existing = await self._repository.get_by_title(update_data["title"])
            if existing and existing.id != post.id:
                raise ValueError("Post title already exists")
        return await self._repository.update(post, update_data)

    async def delete(self, post: Post) -> None:
        await self._repository.delete(post)
