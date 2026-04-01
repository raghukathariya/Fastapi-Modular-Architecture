"""Pydantic field types using built-in validation (Field, BeforeValidator, Annotated)."""
from typing import Annotated

from pydantic import Field
from pydantic.functional_validators import BeforeValidator


def _strip_lower(v: str) -> str:
    if isinstance(v, str):
        return v.strip().lower()
    return v


def _strip_lower_optional(v: str | None) -> str | None:
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return None
    return v.strip().lower() if isinstance(v, str) else v


def _strip_upper(v: str | None) -> str | None:
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return None
    return v.strip().upper() if isinstance(v, str) else v


def _strip(v: str | None) -> str | None:
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        return s if s else None
    return v


def _strip_required(v: str) -> str:
    if isinstance(v, str):
        s = v.strip()
        if s:
            return s
    raise ValueError("Value cannot be empty or whitespace only")


# Username: lowercase, alphanumeric, underscore
Username = Annotated[
    str,
    BeforeValidator(_strip_lower),
    Field(pattern=r"^[a-z0-9_]{2,64}$", description="Lowercase, alphanumeric, underscore"),
]

# Username optional (for updates)
UsernameOptional = Annotated[
    str | None,
    BeforeValidator(_strip_lower_optional),
    Field(None, pattern=r"^[a-z0-9_]{2,64}$", description="Unique username"),
]

# Module: lowercase, alphanumeric, underscore
ModuleName = Annotated[
    str,
    BeforeValidator(_strip_lower),
    Field(pattern=r"^[a-z0-9_]{1,100}$", description="Lowercase, alphanumeric, underscore"),
]

# Module optional (for updates)
ModuleNameOptional = Annotated[
    str | None,
    BeforeValidator(_strip_lower_optional),
    Field(None, pattern=r"^[a-z0-9_]{1,100}$"),
]

# Short code: uppercase, alphanumeric, underscore (e.g. ADMIN). None for empty.
ShortCodeOptional = Annotated[
    str | None,
    BeforeValidator(_strip_upper),
    Field(None, pattern=r"^[A-Z0-9_]{1,50}$", description="Uppercase, alphanumeric, underscore"),
]

# Permission code: lowercase, alphanumeric, underscore
PermissionCode = Annotated[
    str,
    BeforeValidator(_strip_lower),
    Field(pattern=r"^[a-z0-9_]{1,64}$", description="Lowercase, alphanumeric, underscore"),
]

# Mobile: 10-20 chars, digits and common separators
Mobile = Annotated[
    str | None,
    BeforeValidator(_strip),
    Field(None, pattern=r"^\+?[\d\s\-\(\)]{10,20}$", max_length=20),
]

# Stripped string (required)
StrippedStr = Annotated[str, BeforeValidator(_strip_required)]

# Stripped string (optional)
StrippedStrOptional = Annotated[str | None, BeforeValidator(_strip)]
