from .interface import PermissionRepositoryInterface
from .postgres_permission_repository import PostgresPermissionRepository

__all__ = ["PermissionRepositoryInterface", "PostgresPermissionRepository"]
