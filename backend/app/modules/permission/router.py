"""Permission API routes - HTTP layer only (Single Responsibility)."""
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status as http_status
from app.core.dependencies import get_authenticated_user, get_permission_service
from app.core.utils import get_or_404
from app.modules.permission.service import PermissionService
from app.modules.permission.schemas import PermissionCreate, PermissionUpdate, PermissionResponse

router = APIRouter(
    prefix="/permissions",
    tags=["permissions"],
    dependencies=[Depends(get_authenticated_user)],  # Token required for all permission endpoints
)


@router.get(
    "",
    response_model=list[PermissionResponse],
    summary="List permissions",
    description="Get paginated list of all permissions. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}},
)
async def list_permissions(
    skip: int = 0,
    limit: int = 100,
    service: Annotated[PermissionService, Depends(get_permission_service)] = None,
):
    permissions = await service.get_all(skip=skip, limit=limit)
    return [PermissionResponse.from_entity(p) for p in permissions]


@router.post(
    "",
    response_model=PermissionResponse,
    status_code=http_status.HTTP_201_CREATED,
    summary="Create permission",
    description="Create a new permission module. Requires Bearer token.",
    responses={
        400: {"description": "Permission module already exists"},
        401: {"description": "Missing or invalid token"},
    },
)
async def create_permission(
    payload: PermissionCreate,
    service: Annotated[PermissionService, Depends(get_permission_service)] = None,
):
    try:
        perm = await service.create(payload)
        return PermissionResponse.from_entity(perm)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/{permission_id}",
    response_model=PermissionResponse,
    summary="Get permission by ID",
    description="Get a permission by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Permission not found"}},
)
async def get_permission(
    permission_id: int,
    service: Annotated[PermissionService, Depends(get_permission_service)] = None,
):
    perm = get_or_404(await service.get_by_id(permission_id), "Permission not found")
    return PermissionResponse.from_entity(perm)


@router.patch(
    "/{permission_id}",
    response_model=PermissionResponse,
    summary="Update permission",
    description="Update a permission by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Permission not found"}},
)
async def update_permission(
    permission_id: int,
    payload: PermissionUpdate,
    service: Annotated[PermissionService, Depends(get_permission_service)] = None,
):
    perm = get_or_404(await service.get_by_id(permission_id), "Permission not found")
    perm = await service.update(perm, payload)
    return PermissionResponse.from_entity(perm)


@router.delete(
    "/{permission_id}",
    status_code=http_status.HTTP_204_NO_CONTENT,
    summary="Delete permission",
    description="Soft delete a permission by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Permission not found"}},
)
async def delete_permission(
    permission_id: int,
    service: Annotated[PermissionService, Depends(get_permission_service)] = None,
):
    perm = get_or_404(await service.get_by_id(permission_id), "Permission not found")
    await service.delete(perm)
