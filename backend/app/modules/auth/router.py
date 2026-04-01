"""Auth API routes - HTTP layer only (Single Responsibility)."""
from typing import Annotated
from fastapi import APIRouter, Depends, Request, Response
from app.modules.user.models import User
from app.core.dependencies import get_authenticated_user, get_auth_service, COOKIE_NAME
from app.core.rate_limit import limiter
from app.config import settings
from app.modules.auth.service import AuthService
from app.modules.auth.schemas import (
    LoginRequest,
    RegisterRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    TokenResponse,
    MessageResponse,
)

COOKIE_MAX_AGE = 60 * 60 * 24  # 24 hours

router = APIRouter(prefix="/auth", tags=["auth"])

# Rate limit for auth endpoints (stricter to prevent brute force)
_auth_limit = settings.rate_limit_auth if settings.rate_limit_enabled else "1000/minute"


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login",
    description="Authenticate with email and password. Returns JWT access token for protected endpoints.",
    responses={401: {"description": "Invalid email or password"}},
)
@limiter.limit(_auth_limit)
async def login(
    request: Request,
    response: Response,
    payload: LoginRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    result = await auth_service.login(payload.email, payload.password)

    # Set auth cookie for cookie-based sessions
    response.set_cookie(
        key=COOKIE_NAME,
        value=result["access_token"],
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        secure=settings.env != "development",
        samesite="lax",
        path="/",
    )
    return TokenResponse(**result)


@router.post(
    "/register",
    response_model=MessageResponse,
    summary="Register",
    description="Create a new user account.",
    responses={400: {"description": "Email or username already registered"}},
)
@limiter.limit(_auth_limit)
async def register(
    request: Request,
    payload: RegisterRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    await auth_service.register(payload)
    return MessageResponse(message="User registered successfully")


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    summary="Forgot password",
    description="Request password reset. Sends email if account exists (no error if not found).",
)
@limiter.limit(_auth_limit)
async def forgot_password(
    request: Request,
    payload: ForgotPasswordRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    await auth_service.forgot_password(payload.email)
    return MessageResponse(message="If the email exists, a reset link has been sent")


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password",
    description="Reset password using token from forgot-password email.",
    responses={400: {"description": "Invalid or expired token"}},
)
@limiter.limit(_auth_limit)
async def reset_password(
    request: Request,
    payload: ResetPasswordRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    await auth_service.reset_password(payload.token, payload.password)
    return MessageResponse(message="Password reset successfully")


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Logout",
    description="Logout current user. Clears auth cookie.",
    responses={401: {"description": "Missing or invalid token"}},
)
async def logout(
    _: Annotated[User, Depends(get_authenticated_user)],
    response: Response,
):
    response.delete_cookie(key=COOKIE_NAME, path="/")
    return MessageResponse(message="Logged out successfully")
