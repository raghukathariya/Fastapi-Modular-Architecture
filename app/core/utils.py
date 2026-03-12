"""Common utilities."""
from typing import TypeVar
from fastapi import HTTPException

T = TypeVar("T")


def get_or_404(entity: T | None, detail: str = "Not found") -> T:
    """Raise 404 if entity is None. Returns entity otherwise (Liskov Substitution)."""
    if entity is None:
        raise HTTPException(status_code=404, detail=detail)
    return entity
