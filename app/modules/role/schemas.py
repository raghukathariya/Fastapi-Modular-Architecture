"""Role schemas."""
from datetime import datetime
from pydantic import BaseModel, Field
from app.core.field_types import ShortCodeOptional, StrippedStr, StrippedStrOptional
from app.core.schemas import PermissionItemBase
from app.modules.role.models import Role


class RoleBase(BaseModel):
    """Base role fields."""

    name: StrippedStr = Field(..., min_length=1, max_length=100, description="Role display name")
    short_code: ShortCodeOptional = Field(None, description="Short code (e.g. ADMIN, USER)")
    description: StrippedStrOptional = Field(None, max_length=500, description="Role description")
    permissions: list[PermissionItemBase] = Field(
        default_factory=list,
        description="List of permissions (code, name)",
    )
    is_active: bool = Field(True, description="Role active status")
    redirect_after_login: str = Field(
        "/admin/dashboard",
        description="Redirect path after login",
    )


class RoleCreate(RoleBase):
    """Create role payload."""

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Admin",
                    "short_code": "ADMIN",
                    "description": "Administrator role",
                    "permissions": [{"code": "user_create", "name": "Create User"}],
                    "is_active": True,
                }
            ]
        }
    }


class RoleUpdate(BaseModel):
    name: StrippedStrOptional = Field(None, min_length=1, max_length=100)
    short_code: ShortCodeOptional = None
    description: StrippedStrOptional = Field(None, max_length=500)
    permissions: list[PermissionItemBase] | None = None
    is_active: bool | None = None
    redirect_after_login: str | None = None


class RoleResponse(BaseModel):
    id: int
    name: str
    short_code: str | None = None
    description: str | None = None
    permissions: list[PermissionItemBase] = []
    is_active: bool = True
    redirect_after_login: str = "/admin/dashboard"
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_entity(cls, role: Role) -> "RoleResponse":
        """Map Role entity to RoleResponse (DRY)."""
        return cls(
            id=role.id,
            name=role.name,
            short_code=role.short_code,
            description=role.description,
            permissions=role.permissions or [],
            is_active=role.is_active,
            redirect_after_login=role.redirect_after_login or "/admin/dashboard",
            created_at=role.created_at,
            updated_at=role.updated_at,
        )
