"""Post schemas."""
from datetime import datetime

from pydantic import BaseModel, Field

from app.core.field_types import StrippedStr, StrippedStrOptional
from app.modules.post.models import Post


class PostBase(BaseModel):
    """Base post fields."""

    title: StrippedStr = Field(..., min_length=1, max_length=255, description="Post title")
    content: StrippedStrOptional = Field(None, description="Post content/body")
    is_published: bool = Field(False, description="Publish status")


class PostCreate(PostBase):
    """Create post payload."""


class PostUpdate(BaseModel):
    """Update post payload (all fields optional)."""

    title: StrippedStrOptional = Field(None, min_length=1, max_length=255)
    content: StrippedStrOptional = None
    is_published: bool | None = None


class PostResponse(PostBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_entity(cls, post: Post) -> "PostResponse":
        """Map Post entity to PostResponse (DRY)."""
        return cls(
            id=post.id,
            title=post.title,
            content=post.content,
            is_published=post.is_published,
            created_at=post.created_at,
            updated_at=post.updated_at,
        )
