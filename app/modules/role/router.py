"""Role API routes - HTTP layer only (Single Responsibility)."""
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status as http_status
from app.core.dependencies import get_authenticated_user, get_role_service
from app.core.utils import get_or_404
from app.modules.role.service import RoleService
from app.modules.role.schemas import RoleCreate, RoleUpdate, RoleResponse

router = APIRouter(
    prefix="/roles",
    tags=["roles"],
    dependencies=[Depends(get_authenticated_user)],  # Token required for all role endpoints
)


@router.get(
    "",
    response_model=list[RoleResponse],
    summary="List roles",
    description="Get paginated list of all roles. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}},
)
async def list_roles(
    skip: int = 0,
    limit: int = 100,
    service: Annotated[RoleService, Depends(get_role_service)] = None,
):
    roles = await service.get_all(skip=skip, limit=limit)
    return [RoleResponse.from_entity(r) for r in roles]


@router.post(
    "",
    response_model=RoleResponse,
    status_code=http_status.HTTP_201_CREATED,
    summary="Create role",
    description="Create a new role. Requires Bearer token.",
    responses={
        400: {"description": "Role with short code already exists"},
        401: {"description": "Missing or invalid token"},
    },
)
async def create_role(
    payload: RoleCreate,
    service: Annotated[RoleService, Depends(get_role_service)] = None,
):
    try:
        role = await service.create(payload)
        return RoleResponse.from_entity(role)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/{role_id}",
    response_model=RoleResponse,
    summary="Get role by ID",
    description="Get a role by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Role not found"}},
)
async def get_role(
    role_id: int,
    service: Annotated[RoleService, Depends(get_role_service)] = None,
):
    role = get_or_404(await service.get_by_id(role_id), "Role not found")
    return RoleResponse.from_entity(role)


@router.patch(
    "/{role_id}",
    response_model=RoleResponse,
    summary="Update role",
    description="Update a role by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Role not found"}},
)
async def update_role(
    role_id: int,
    payload: RoleUpdate,
    service: Annotated[RoleService, Depends(get_role_service)] = None,
):
    role = get_or_404(await service.get_by_id(role_id), "Role not found")
    role = await service.update(role, payload)
    return RoleResponse.from_entity(role)


@router.delete(
    "/{role_id}",
    status_code=http_status.HTTP_204_NO_CONTENT,
    summary="Delete role",
    description="Soft delete a role by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Role not found"}},
)
async def delete_role(
    role_id: int,
    service: Annotated[RoleService, Depends(get_role_service)] = None,
):
    role = get_or_404(await service.get_by_id(role_id), "Role not found")
    await service.delete(role)
