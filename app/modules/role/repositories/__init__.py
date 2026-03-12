from .interface import RoleRepositoryInterface
from .postgres_role_repository import PostgresRoleRepository

__all__ = ["RoleRepositoryInterface", "PostgresRoleRepository"]
