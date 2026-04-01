"""OpenAPI/Swagger documentation configuration."""
from fastapi.openapi.utils import get_openapi

# Common response descriptions for Swagger
RESPONSES = {
    401: {"description": "Unauthorized - Invalid or missing Bearer token"},
    403: {"description": "Forbidden - User account is inactive"},
    404: {"description": "Not found - Resource does not exist"},
    422: {"description": "Validation error - Invalid request body"},
}

TAG_METADATA = [
    {
        "name": "auth",
        "description": "Authentication endpoints. Login and register are public; logout requires Bearer token.",
    },
    {
        "name": "users",
        "description": "User management. All endpoints require Bearer token.",
    },
    {
        "name": "permissions",
        "description": "Permission management. All endpoints require Bearer token.",
    },
    {
        "name": "roles",
        "description": "Role management. All endpoints require Bearer token.",
    },
    {
        "name": "posts",
        "description": "Post management on Oracle database. All endpoints require Bearer token.",
    },
    {
        "name": "uploads",
        "description": "Centralized file upload. Single or multiple. Returns upload_id to store in entity fields.",
    },
]


def create_openapi(app):
    """Create custom OpenAPI schema with Bearer auth and tag descriptions."""

    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema
        openapi_schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )
        openapi_schema.setdefault("components", {}).setdefault("securitySchemes", {})
        openapi_schema["components"]["securitySchemes"]["BearerAuth"] = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT token from POST /api/auth/login",
        }
        app.openapi_schema = openapi_schema
        return app.openapi_schema

    return custom_openapi
