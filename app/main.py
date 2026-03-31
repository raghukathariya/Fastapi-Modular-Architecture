"""FastAPI application entry point."""
import traceback
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from pathlib import Path

from app.config import settings
from app.core.db_exceptions import DatabaseError
from app.core.logging import get_logger
from sqlalchemy import text
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.database import init_postgres, engine
from app.core.oracle_database import init_oracle, oracle_engine
from app.core.mongodb import init_mongodb
from app.core.seed import seed_admin_user
from app.core.openapi import create_openapi, TAG_METADATA
from app.core.security_middleware import SecurityHeadersMiddleware
from app.core.rate_limit import limiter
# Import models so they're registered with SQLAlchemy Base
from app.modules.permission.models import Permission  # noqa: F401
from app.modules.role.models import Role  # noqa: F401
from app.modules.post.models import Post  # noqa: F401
from app.modules.auth.router import router as auth_router
from app.modules.user.router import router as user_router
from app.modules.permission.router import router as permission_router
from app.modules.role.router import router as role_router
from app.modules.post.router import router as post_router
from app.modules.common.router import router as upload_router
from app.modules.site.router import router as site_router

logger = get_logger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI, skip_db_init: bool = False):
    """Initialize databases on startup (skip for tests)."""
    logger.info("Starting application", extra={"env": settings.env})
    if not skip_db_init:
        await init_postgres()
        await init_oracle()
        await init_mongodb()
        await seed_admin_user()
        logger.info("Databases initialized")
    yield
    logger.info("Shutting down application")


def create_app(skip_db_init: bool = False) -> FastAPI:
    """Application factory for testing (skip_db_init=True) or production."""
    def _lifespan(a: FastAPI):
        return lifespan(a, skip_db_init=skip_db_init)

    app = FastAPI(
        title="FastAPI Auth API",
        docs_url=None if (settings.disable_docs_in_production and settings.is_production) else "/docs",
        redoc_url=None if (settings.disable_docs_in_production and settings.is_production) else "/redoc",
        openapi_url=None if (settings.disable_docs_in_production and settings.is_production) else "/openapi.json",
        description="""
## Overview
Auth, User, Permission, Role, and Post management API with PostgreSQL, MongoDB, and Oracle.

## Authentication
- **Public**: `POST /api/auth/login`, `register`, `forgot-password`, `reset-password`
- **Protected**: All other `/api/*` endpoints require `Authorization: Bearer <token>`
- Get token via `POST /api/auth/login`, then use **Authorize** button above
    """,
        version="1.0.0",
        lifespan=_lifespan,
        swagger_ui_parameters={"persistAuthorization": True},
        openapi_tags=TAG_METADATA,
    )

    # Rate limiting
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    @app.exception_handler(DatabaseError)
    async def database_error_handler(_request: Request, exc: DatabaseError):
        """Return 500 without exposing internal DB details."""
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    # TrustedHostMiddleware - reject requests with wrong Host header (production)
    if settings.allowed_hosts_list:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts_list)

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept"],
    )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        """Log unhandled exceptions and return a safe response."""
        tb = traceback.format_exc()
        logger.error(
            "Unhandled exception",
            exc_info=True,
            extra={
                "path": str(request.url.path),
                "method": request.method,
                "traceback": tb,
            },
        )
        # In production, avoid exposing internal details
        detail = "Internal server error" if settings.env.lower() in ("production", "prod") else str(exc)
        return JSONResponse(
            status_code=500,
            content={"detail": detail},
        )

    prefix = settings.route_prefix
    app.include_router(auth_router, prefix=prefix)
    app.include_router(user_router, prefix=prefix)
    app.include_router(permission_router, prefix=prefix)
    app.include_router(role_router, prefix=prefix)
    app.include_router(post_router, prefix=prefix)
    app.include_router(upload_router, prefix=prefix)
    app.include_router(site_router)

    # Serve uploaded files (create dir if missing)
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=str(upload_dir)), name="uploads")

    @app.get("/", summary="Root", description="API info and links to documentation.")
    async def root():
        return {"message": "FastAPI Auth API", "docs": "/docs", "redoc": "/redoc"}

    @app.get("/health", summary="Health check", description="Health check endpoint.")
    async def health():
        return {"status": "ok"}

    @app.get(
        "/health/db",
        summary="Database health check",
        description="Verify PostgreSQL, Oracle, and MongoDB connectivity.",
    )
    async def health_db():
        """Check database connections. Returns 200 if both OK, 503 if any fail."""
        postgres_ok = False
        oracle_ok = False
        mongodb_ok = False
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            postgres_ok = True
        except Exception as e:
            logger.warning("PostgreSQL health check failed", extra={"error": str(e)})
        try:
            async with oracle_engine.connect() as conn:
                await conn.execute(text("SELECT 1 FROM DUAL"))
            oracle_ok = True
        except Exception as e:
            logger.warning("Oracle health check failed", extra={"error": str(e)})
        try:
            client = AsyncIOMotorClient(settings.mongodb_url)
            await client.admin.command("ping")
            mongodb_ok = True
        except Exception as e:
            logger.warning("MongoDB health check failed", extra={"error": str(e)})
        status = "ok" if (postgres_ok and oracle_ok and mongodb_ok) else "degraded"
        return JSONResponse(
            status_code=200 if postgres_ok and oracle_ok and mongodb_ok else 503,
            content={
                "status": status,
                "postgres": "ok" if postgres_ok else "error",
                "oracle": "ok" if oracle_ok else "error",
                "mongodb": "ok" if mongodb_ok else "error",
            },
        )

    app.openapi = create_openapi(app)
    return app


app = create_app()
