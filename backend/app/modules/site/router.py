"""Site routes - public pages (Home, etc.)."""
from fastapi import APIRouter

router = APIRouter(tags=["site"])


@router.get(
    "/",
    summary="Home",
    description="Home page API response.",
)
async def home():
    """Return home page data as API response."""
    return {
        "title": "Welcome",
        "message": "FastAPI Auth API – Auth, User, Permission, and Role management with PostgreSQL and MongoDB.",
        "links": {
            "docs": "/docs",
            "redoc": "/redoc",
            "login": "/api/auth/login",
        },
    }
