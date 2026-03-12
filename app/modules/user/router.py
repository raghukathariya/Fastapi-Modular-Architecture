"""User API routes - HTTP layer only (Single Responsibility)."""
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from app.core.dependencies import get_authenticated_user, get_user_service
from app.core.utils import get_or_404
from app.modules.user.models import User
from app.modules.user.service import UserService
from app.modules.user.schemas import UserCreate, UserUpdate, UserResponse

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_authenticated_user)],  # Token required for all user endpoints
)


@router.get(
    "",
    response_model=list[UserResponse],
    summary="List users",
    description="Get paginated list of all users. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}},
)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    user_service: Annotated[UserService, Depends(get_user_service)] = None,
):
    users = await user_service.get_all(skip=skip, limit=limit)
    return [UserResponse.from_entity(u) for u in users]


@router.post(
    "",
    response_model=UserResponse,
    status_code=201,
    summary="Create user",
    description="Create a new user. Requires Bearer token.",
    responses={
        400: {"description": "Email or username already registered"},
        401: {"description": "Missing or invalid token"},
    },
)
async def create_user(
    payload: UserCreate,
    user_service: Annotated[UserService, Depends(get_user_service)] = None,
):
    existing = await user_service.get_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    existing = await user_service.get_by_username(payload.user_name)
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")
    user = await user_service.create(payload)
    return UserResponse.from_entity(user)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get the authenticated user's profile. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}},
)
async def get_me(current_user: Annotated[User, Depends(get_authenticated_user)]):
    return UserResponse.from_entity(current_user)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Get a user by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "User not found"}},
)
async def get_user(
    user_id: str,
    user_service: Annotated[UserService, Depends(get_user_service)] = None,
):
    user = get_or_404(await user_service.get_by_id(user_id), "User not found")
    return UserResponse.from_entity(user)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update a user by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "User not found"}},
)
async def update_user(
    user_id: str,
    payload: UserUpdate,
    user_service: Annotated[UserService, Depends(get_user_service)] = None,
):
    user = get_or_404(await user_service.get_by_id(user_id), "User not found")
    user = await user_service.update(user, payload)
    return UserResponse.from_entity(user)


@router.delete(
    "/{user_id}",
    status_code=204,
    summary="Delete user",
    description="Soft delete a user by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "User not found"}},
)
async def delete_user(
    user_id: str,
    user_service: Annotated[UserService, Depends(get_user_service)] = None,
):
    user = get_or_404(await user_service.get_by_id(user_id), "User not found")
    await user_service.delete(user)
