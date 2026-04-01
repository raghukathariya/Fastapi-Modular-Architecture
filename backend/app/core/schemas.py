"""Shared schemas (DRY - used across modules)."""
from pydantic import BaseModel, Field

from app.core.field_types import PermissionCode, StrippedStr


class PermissionItemBase(BaseModel):
    """Shared permission item (code + name) - used by Permission and Role modules."""

    code: PermissionCode = Field(..., description="Permission code (e.g. user_create)")
    name: StrippedStr = Field(..., min_length=1, description="Permission display name")
