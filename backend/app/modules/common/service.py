"""Common module service (e.g. UploadService)."""
from pathlib import Path

from fastapi import UploadFile, HTTPException, status

from app.config import settings
from app.modules.common.validator import (
    validate_file,
    generate_upload_id,
    safe_filename,
)
from app.modules.common.models import Upload


class UploadService:
    """Centralized upload service with validation."""

    def __init__(self, upload_dir: str | Path | None = None):
        self._upload_dir = Path(upload_dir or settings.upload_dir)
        self._upload_dir.mkdir(parents=True, exist_ok=True)

    async def upload_single(
        self,
        file: UploadFile,
        *,
        user_id: str | None = None,
        allowed_extensions: set[str] | None = None,
        max_size: int | None = None,
    ) -> Upload:
        """Upload a single file. Returns Upload with upload_id for entity field."""
        validate_file(file, allowed_extensions=allowed_extensions, max_size=max_size)
        return await self._save_file(file, user_id=user_id)

    async def upload_multiple(
        self,
        files: list[UploadFile],
        *,
        user_id: str | None = None,
        allowed_extensions: set[str] | None = None,
        max_size: int | None = None,
        max_files: int = 10,
    ) -> list[Upload]:
        """Upload multiple files. Returns list of Uploads with upload_ids."""
        if len(files) > max_files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Too many files. Max: {max_files}",
            )
        if not files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No files provided",
            )

        uploads: list[Upload] = []
        for file in files:
            validate_file(file, allowed_extensions=allowed_extensions, max_size=max_size)
            upload = await self._save_file(file, user_id=user_id)
            uploads.append(upload)
        return uploads

    async def _save_file(
        self,
        file: UploadFile,
        *,
        user_id: str | None = None,
    ) -> Upload:
        """Save file to disk and create Upload record."""
        upload_id = generate_upload_id()
        original = file.filename or "unknown"
        stored_name = safe_filename(original, upload_id)
        file_path = self._upload_dir / stored_name

        content = await file.read()
        total_size = len(content)
        if total_size > settings.upload_max_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Max size: {settings.upload_max_size_mb}MB",
            )
        file_path.write_bytes(content)

        relative_path = stored_name
        return await self._create_upload_record(
            upload_id=upload_id,
            filename=stored_name,
            original_filename=original,
            content_type=file.content_type or "application/octet-stream",
            size=total_size,
            path=relative_path,
            user_id=user_id,
        )

    async def _create_upload_record(
        self,
        *,
        upload_id: str,
        filename: str,
        original_filename: str,
        content_type: str,
        size: int,
        path: str,
        user_id: str | None,
    ) -> Upload:
        """Create and persist Upload record. Override in tests to skip DB."""
        upload_doc = Upload(
            upload_id=upload_id,
            filename=filename,
            original_filename=original_filename,
            content_type=content_type,
            size=size,
            path=path,
            uploaded_by=user_id,
        )
        await upload_doc.insert()
        return upload_doc

    async def get_by_upload_id(self, upload_id: str) -> Upload | None:
        """Get upload by upload_id (for serving or validation)."""
        return await Upload.find_one(
            Upload.upload_id == upload_id,
            Upload.deleted_at == None,  # noqa: E711
        )
