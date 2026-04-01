"""FastAPI dependencies and DI wiring (Dependency Inversion)."""
from typing import Annotated
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_postgres_session
from app.core.oracle_database import get_oracle_session
from app.core.security import decode_access_token
from app.modules.user.models import User
from app.modules.user.repositories.interface import UserRepositoryInterface
from app.modules.user.repositories.mongo_user_repository import MongoUserRepository
from app.modules.user.service import UserService
from app.modules.permission.repositories.interface import PermissionRepositoryInterface
from app.modules.permission.repositories.postgres_permission_repository import PostgresPermissionRepository
from app.modules.permission.service import PermissionService
from app.modules.role.repositories.interface import RoleRepositoryInterface
from app.modules.role.repositories.postgres_role_repository import PostgresRoleRepository
from app.modules.role.service import RoleService
from app.modules.auth.service import AuthService
from app.modules.post.repositories.interface import PostRepositoryInterface
from app.modules.post.repositories.oracle_post_repository import OraclePostRepository
from app.modules.post.service import PostService


# Token-based auth: use "Authorization: Bearer <token>" header
security = HTTPBearer(auto_error=False)

COOKIE_NAME = "auth_token"


# --- Repository dependencies ---

async def get_user_repository() -> UserRepositoryInterface:
    """Provide UserRepository implementation (MongoDB)."""
    return MongoUserRepository()


async def get_permission_repository(
    session: Annotated[AsyncSession, Depends(get_postgres_session)],
) -> PermissionRepositoryInterface:
    """Provide PermissionRepository implementation (PostgreSQL)."""
    return PostgresPermissionRepository(session)


async def get_role_repository(
    session: Annotated[AsyncSession, Depends(get_postgres_session)],
) -> RoleRepositoryInterface:
    """Provide RoleRepository implementation (PostgreSQL)."""
    return PostgresRoleRepository(session)


async def get_post_repository(
    session: Annotated[AsyncSession, Depends(get_oracle_session)],
) -> PostRepositoryInterface:
    """Provide PostRepository implementation (Oracle)."""
    return OraclePostRepository(session)


# --- Service dependencies ---

async def get_user_service(
    repo: Annotated[UserRepositoryInterface, Depends(get_user_repository)],
) -> UserService:
    """Provide UserService with repository injected."""
    return UserService(repository=repo)


async def get_permission_service(
    repo: Annotated[PermissionRepositoryInterface, Depends(get_permission_repository)],
) -> PermissionService:
    """Provide PermissionService with repository injected."""
    return PermissionService(repository=repo)


async def get_role_service(
    repo: Annotated[RoleRepositoryInterface, Depends(get_role_repository)],
) -> RoleService:
    """Provide RoleService with repository injected."""
    return RoleService(repository=repo)


async def get_post_service(
    repo: Annotated[PostRepositoryInterface, Depends(get_post_repository)],
) -> PostService:
    """Provide PostService with repository injected."""
    return PostService(repository=repo)


async def get_auth_service(
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> AuthService:
    """Provide AuthService with UserService injected."""
    return AuthService(user_service=user_service)


# --- Auth dependencies ---

def _get_token_from_request(request: Request) -> str | None:
    """Extract token from Authorization header or auth_token cookie."""
    # Try Authorization header first
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header[7:]
    # Fall back to cookie
    return request.cookies.get(COOKIE_NAME)


async def get_authenticated_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> User:
    """Validate Bearer token or cookie and return authenticated user."""
    token = _get_token_from_request(request)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    return user
