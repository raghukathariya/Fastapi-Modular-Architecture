"""Auth schemas."""
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.field_types import Mobile, StrippedStr, StrippedStrOptional, Username
from app.core.password_validation import validate_password


class LoginRequest(BaseModel):
    """Login credentials."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=1, max_length=128, description="User password")

    model_config = {
        "json_schema_extra": {
            "examples": [{"email": "user@example.com", "password": "Password123!"}]
        }
    }


class RegisterRequest(BaseModel):
    """User registration payload."""

    user_name: Username = Field(..., description="Unique username (lowercase, alphanumeric, underscore)")
    first_name: StrippedStr = Field(..., min_length=1, max_length=100, description="First name")
    last_name: StrippedStr = Field(..., min_length=1, max_length=100, description="Last name")
    middle_name: StrippedStrOptional = Field(None, max_length=100, description="Middle name")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password (see validation rules)")
    mobile: Mobile = Field(None, description="Phone number")
    gender: StrippedStrOptional = Field(None, max_length=20, description="Gender")

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        valid, msg = validate_password(v)
        if not valid:
            raise ValueError(msg)
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "user_name": "johndoe",
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john@example.com",
                    "password": "Password123!",
                }
            ]
        }
    }


class ForgotPasswordRequest(BaseModel):
    """Forgot password request."""

    email: EmailStr = Field(..., description="Email to send reset link")


class ResetPasswordRequest(BaseModel):
    """Reset password with token."""

    token: str = Field(..., max_length=256, description="Reset token from email")
    password: str = Field(..., description="New password")

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        valid, msg = validate_password(v)
        if not valid:
            raise ValueError(msg)
        return v


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    user: dict = Field(..., description="User info (id, user_name, email, etc.)")


class MessageResponse(BaseModel):
    """Generic message response."""

    message: str = Field(..., description="Response message")
