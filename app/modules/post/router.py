"""Post API routes - HTTP layer only (Single Responsibility)."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status as http_status

from app.core.dependencies import get_authenticated_user, get_post_service
from app.core.utils import get_or_404
from app.modules.post.schemas import PostCreate, PostResponse, PostUpdate
from app.modules.post.service import PostService

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
    dependencies=[Depends(get_authenticated_user)],  # Token required for all post endpoints
)


@router.get(
    "",
    response_model=list[PostResponse],
    summary="List posts",
    description="Get paginated list of all posts. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}},
)
async def list_posts(
    skip: int = 0,
    limit: int = 100,
    service: Annotated[PostService, Depends(get_post_service)] = None,
):
    posts = await service.get_all(skip=skip, limit=limit)
    return [PostResponse.from_entity(p) for p in posts]


@router.post(
    "",
    response_model=PostResponse,
    status_code=http_status.HTTP_201_CREATED,
    summary="Create post",
    description="Create a new post. Requires Bearer token.",
    responses={
        400: {"description": "Post title already exists"},
        401: {"description": "Missing or invalid token"},
    },
)
async def create_post(
    payload: PostCreate,
    service: Annotated[PostService, Depends(get_post_service)] = None,
):
    try:
        post = await service.create(payload)
        return PostResponse.from_entity(post)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/{post_id}",
    response_model=PostResponse,
    summary="Get post by ID",
    description="Get a post by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Post not found"}},
)
async def get_post(
    post_id: int,
    service: Annotated[PostService, Depends(get_post_service)] = None,
):
    post = get_or_404(await service.get_by_id(post_id), "Post not found")
    return PostResponse.from_entity(post)


@router.patch(
    "/{post_id}",
    response_model=PostResponse,
    summary="Update post",
    description="Update a post by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Post not found"}},
)
async def update_post(
    post_id: int,
    payload: PostUpdate,
    service: Annotated[PostService, Depends(get_post_service)] = None,
):
    post = get_or_404(await service.get_by_id(post_id), "Post not found")
    try:
        post = await service.update(post, payload)
        return PostResponse.from_entity(post)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete(
    "/{post_id}",
    status_code=http_status.HTTP_204_NO_CONTENT,
    summary="Delete post",
    description="Soft delete a post by ID. Requires Bearer token.",
    responses={401: {"description": "Missing or invalid token"}, 404: {"description": "Post not found"}},
)
async def delete_post(
    post_id: int,
    service: Annotated[PostService, Depends(get_post_service)] = None,
):
    post = get_or_404(await service.get_by_id(post_id), "Post not found")
    await service.delete(post)
