"""Common module models (e.g. Upload)."""
from datetime import datetime, timezone
from typing import Optional
from beanie import Document, Indexed
from pydantic import Field


class Upload(Document):
    """Upload document - stores file metadata. Use upload_id in entity fields."""

    upload_id: Indexed(str, unique=True)  # Store this in entity fields (e.g. avatar_id)
    filename: str  # Stored filename on disk
    original_filename: str
    content_type: str
    size: int
    path: str  # Relative path from upload_dir
    uploaded_by: Optional[str] = None  # User ID
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  # noqa: B008
    deleted_at: Optional[datetime] = None

    class Settings:
        name = "uploads"
        indexes = ["upload_id"]
