"""File upload validation."""
import secrets
from pathlib import Path

from fastapi import UploadFile, HTTPException, status

from app.config import settings


def get_file_extension(filename: str) -> str:
    """Extract extension from filename (lowercase, no dot)."""
    return Path(filename).suffix.lstrip(".").lower() if filename else ""


def validate_file(
    file: UploadFile,
    *,
    allowed_extensions: set[str] | None = None,
    max_size: int | None = None,
) -> None:
    """Validate a single file. Raises HTTPException on failure."""
    ext = get_file_extension(file.filename or "")
    allowed = allowed_extensions or settings.upload_allowed_extensions_list
    max_bytes = max_size or settings.upload_max_bytes

    if not file.filename or not file.filename.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    if ext not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type '.{ext}' not allowed. Allowed: {', '.join(sorted(allowed))}",
        )

    if file.size is not None and file.size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size: {settings.upload_max_size_mb}MB",
        )


def generate_upload_id() -> str:
    """Generate unique upload ID for storing in entity fields."""
    return secrets.token_urlsafe(16)


def safe_filename(original: str, upload_id: str) -> str:
    """Generate safe stored filename: upload_id + original extension."""
    ext = Path(original).suffix.lower() if original else ""
    return f"{upload_id}{ext}"
