"""User model (MongoDB)."""
from datetime import datetime
from typing import Optional
from beanie import Document, Indexed
from pydantic import Field


class User(Document):
    """User document stored in MongoDB."""

    user_name: str
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    email: Indexed(str, unique=True)
    password: str
    mobile: Optional[str] = None
    gender: Optional[str] = None
    is_active: bool = True
    email_verified: bool = False
    phone_verified: bool = False

    # Role IDs reference PostgreSQL roles
    role_ids: list[int] = []

    password_reset_token: Optional[str] = None
    password_reset_expires: Optional[datetime] = None

    redirect_after_login: str = "/admin/dashboard"
    language: str = "en"
    avatar_id: Optional[str] = None  # Upload ID from /api/uploads
    timezone: str = "UTC"

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

    class Settings:
        name = "users"
        indexes = ["email", "user_name"]
