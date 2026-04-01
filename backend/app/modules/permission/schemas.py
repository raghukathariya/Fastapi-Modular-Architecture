"""Permission schemas."""
from datetime import datetime
from pydantic import BaseModel, Field
from app.core.field_types import ModuleName, ModuleNameOptional
from app.core.schemas import PermissionItemBase
from app.modules.permission.models import Permission


class PermissionBase(BaseModel):
    """Base permission fields."""

    module: ModuleName = Field(..., description="Module name (e.g. user, product)")
    is_active: bool = Field(True, description="Permission active status")
    permission_lists: list[PermissionItemBase] = Field(
        default_factory=list,
        description="List of permission items (code, name)",
    )


class PermissionCreate(PermissionBase):
    """Create permission payload."""

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "module": "user",
                    "is_active": True,
                    "permission_lists": [
                        {"code": "user_create", "name": "Create User"},
                        {"code": "user_list", "name": "List Users"},
                    ],
                }
            ]
        }
    }


class PermissionUpdate(BaseModel):
    """Update permission payload (all fields optional)."""

    module: ModuleNameOptional = None
    is_active: bool | None = None
    permission_lists: list[PermissionItemBase] | None = None


class PermissionResponse(PermissionBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_entity(cls, perm: Permission) -> "PermissionResponse":
        """Map Permission entity to PermissionResponse (DRY)."""
        return cls(
            id=perm.id,
            module=perm.module,
            is_active=perm.is_active,
            permission_lists=perm.permission_lists or [],
            created_at=perm.created_at,
            updated_at=perm.updated_at,
        )
