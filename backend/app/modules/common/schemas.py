"""Common module schemas (e.g. Upload)."""
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    """Single upload response - store upload_id in your entity field."""

    upload_id: str = Field(..., description="Store this in entity field (e.g. avatar_id)")
    filename: str = Field(..., description="Original filename")
    content_type: str = Field(..., description="MIME type")
    size: int = Field(..., description="File size in bytes")
    path: str = Field(..., description="Filename for URL: /uploads/{path}")


class MultiUploadResponse(BaseModel):
    """Multiple uploads response."""

    uploads: list[UploadResponse] = Field(..., description="List of uploaded files")
    count: int = Field(..., description="Number of files uploaded")
