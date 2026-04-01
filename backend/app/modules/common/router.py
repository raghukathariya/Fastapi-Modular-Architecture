"""Common module routes (e.g. upload)."""
from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile

from app.core.dependencies import get_authenticated_user
from app.modules.user.models import User
from app.modules.common.service import UploadService
from app.modules.common.schemas import UploadResponse, MultiUploadResponse

router = APIRouter(
    prefix="/uploads",
    tags=["uploads"],
    dependencies=[Depends(get_authenticated_user)],
)


def get_upload_service() -> UploadService:
    return UploadService()


@router.post(
    "",
    response_model=UploadResponse,
    status_code=201,
    summary="Upload single file",
    description="Upload a single file. Returns upload_id to store in your entity field (e.g. avatar_id, icon_id).",
    responses={
        400: {"description": "Invalid file type, size, or validation error"},
        401: {"description": "Missing or invalid token"},
    },
)
async def upload_single(
    file: Annotated[UploadFile, File(description="File to upload")],
    current_user: Annotated[User, Depends(get_authenticated_user)],
    service: Annotated[UploadService, Depends(get_upload_service)],
):
    """Upload one file. Store the returned upload_id in your entity's field."""
    upload = await service.upload_single(file, user_id=str(current_user.id))
    return UploadResponse(
        upload_id=upload.upload_id,
        filename=upload.original_filename,
        content_type=upload.content_type,
        size=upload.size,
        path=upload.path,
    )


@router.post(
    "/multiple",
    response_model=MultiUploadResponse,
    status_code=201,
    summary="Upload multiple files",
    description="Upload multiple files. Returns list of upload_ids to store in entity fields.",
    responses={
        400: {"description": "Invalid file type, size, or too many files"},
        401: {"description": "Missing or invalid token"},
    },
)
async def upload_multiple(
    files: Annotated[list[UploadFile], File(description="Files to upload")],
    current_user: Annotated[User, Depends(get_authenticated_user)],
    service: Annotated[UploadService, Depends(get_upload_service)],
):
    """Upload multiple files. Store each upload_id in your entity's field (e.g. attachment_ids)."""
    uploads = await service.upload_multiple(files, user_id=str(current_user.id))
    return MultiUploadResponse(
        uploads=[
            UploadResponse(
                upload_id=u.upload_id,
                filename=u.original_filename,
                content_type=u.content_type,
                size=u.size,
                path=u.path,
            )
            for u in uploads
        ],
        count=len(uploads),
    )
