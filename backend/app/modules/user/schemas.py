"""User schemas."""
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.modules.user.models import User

from app.core.field_types import (
    Mobile,
    StrippedStr,
    StrippedStrOptional,
    Username,
    UsernameOptional,
)


class UserBase(BaseModel):
    """Base user fields."""

    user_name: Username = Field(..., description="Unique username (lowercase, alphanumeric, underscore)")
    first_name: StrippedStr = Field(..., min_length=1, max_length=100, description="First name")
    last_name: StrippedStr = Field(..., min_length=1, max_length=100, description="Last name")
    middle_name: StrippedStrOptional = Field(None, max_length=100, description="Middle name")
    email: EmailStr = Field(..., description="Email address")
    mobile: Mobile = Field(None, description="Phone number")
    gender: StrippedStrOptional = Field(None, max_length=20, description="Gender")
    is_active: bool = Field(True, description="Account active status")
    role_ids: list[int] = Field(default_factory=list, description="PostgreSQL role IDs")

    @field_validator("role_ids")
    @classmethod
    def validate_role_ids(cls, v: list[int]) -> list[int]:
        for i, x in enumerate(v):
            if not isinstance(x, int) or x < 1:
                raise ValueError(f"role_ids[{i}] must be a positive integer")
        return v
    avatar_id: str | None = Field(None, description="Upload ID from /api/uploads")


class UserCreate(UserBase):
    """Create user payload."""

    password: str = Field(..., description="Password (see validation rules)")

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        from app.core.password_validation import validate_password
        valid, msg = validate_password(v)
        if not valid:
            raise ValueError(msg)
        return v


class UserUpdate(BaseModel):
    """Update user payload (all fields optional)."""

    user_name: UsernameOptional = Field(None, description="Unique username")
    first_name: StrippedStrOptional = Field(None, min_length=1, max_length=100)
    last_name: StrippedStrOptional = Field(None, min_length=1, max_length=100)
    middle_name: StrippedStrOptional = Field(None, max_length=100)
    email: EmailStr | None = None
    mobile: Mobile = Field(None)
    gender: StrippedStrOptional = Field(None, max_length=20)
    is_active: bool | None = None
    role_ids: list[int] | None = None
    avatar_id: str | None = None
    password: str | None = None

    @field_validator("role_ids")
    @classmethod
    def validate_role_ids(cls, v: list[int] | None) -> list[int] | None:
        if v is None:
            return None
        for i, x in enumerate(v):
            if not isinstance(x, int) or x < 1:
                raise ValueError(f"role_ids[{i}] must be a positive integer")
        return v

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return v
        from app.core.password_validation import validate_password
        valid, msg = validate_password(v)
        if not valid:
            raise ValueError(msg)
        return v


class UserResponse(BaseModel):
    id: str
    user_name: str
    first_name: str
    last_name: str
    middle_name: str | None = None
    email: str
    mobile: str | None = None
    gender: str | None = None
    is_active: bool = True
    role_ids: list[int] = []
    avatar_id: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_entity(cls, user: User) -> "UserResponse":
        """Map User entity to UserResponse (DRY)."""
        return cls(
            id=str(user.id),
            user_name=user.user_name,
            first_name=user.first_name,
            last_name=user.last_name,
            middle_name=user.middle_name,
            email=user.email,
            mobile=user.mobile,
            gender=user.gender,
            is_active=user.is_active,
            role_ids=user.role_ids or [],
            avatar_id=getattr(user, "avatar_id", None),
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
