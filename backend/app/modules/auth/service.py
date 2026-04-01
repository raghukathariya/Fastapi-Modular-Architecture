"""Auth service - login, register, password reset."""
from datetime import datetime, timedelta, timezone
from typing import Any
import secrets
from app.modules.user.models import User
from app.modules.auth.schemas import RegisterRequest
from app.modules.user.service import UserService
from app.modules.user.schemas import UserCreate, UserUpdate
from app.core.security import verify_password, create_access_token
from fastapi import HTTPException

# Simple in-memory token store for password reset (use Redis in production)
_password_reset_tokens: dict[str, tuple[str, datetime]] = {}


class AuthService:
    """Auth service with UserService injected for testability."""

    def __init__(self, user_service: UserService):
        self._user_service = user_service

    async def login(self, email: str, password: str) -> dict[str, Any]:
        user = await self._user_service.get_by_email(email)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if user.deleted_at:
            raise HTTPException(status_code=403, detail="Account has been deleted")

        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account is inactive")

        if not verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        token = create_access_token(subject=str(user.id))
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "user_name": user.user_name,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
            },
        }

    async def register(self, data: RegisterRequest) -> User:
        existing = await self._user_service.get_by_email(data.email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        existing = await self._user_service.get_by_username(data.user_name)
        if existing:
            raise HTTPException(status_code=400, detail="Username already taken")

        user_create = UserCreate(
            user_name=data.user_name,
            first_name=data.first_name,
            last_name=data.last_name,
            middle_name=data.middle_name,
            email=data.email,
            password=data.password,
            mobile=data.mobile,
            gender=data.gender,
        )
        return await self._user_service.create(user_create)

    async def forgot_password(self, email: str) -> None:
        user = await self._user_service.get_by_email(email)
        if not user:
            return  # Don't reveal if email exists
        token = secrets.token_urlsafe(32)
        expires = datetime.now(timezone.utc) + timedelta(hours=1)
        _password_reset_tokens[token] = (str(user.id), expires)
        # TODO: Send email with reset link
        return

    async def reset_password(self, token: str, new_password: str) -> None:
        if token not in _password_reset_tokens:
            raise HTTPException(status_code=400, detail="Invalid or expired token")
        user_id, expires = _password_reset_tokens[token]
        if datetime.now(timezone.utc) > expires:
            del _password_reset_tokens[token]
            raise HTTPException(status_code=400, detail="Token has expired")
        user = await self._user_service.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=400, detail="User not found")
        await self._user_service.update(user, UserUpdate(password=new_password))
        del _password_reset_tokens[token]
