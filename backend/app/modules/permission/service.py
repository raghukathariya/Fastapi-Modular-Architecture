"""Permission service - business logic (Single Responsibility)."""
from app.modules.permission.models import Permission
from app.modules.permission.repositories.interface import PermissionRepositoryInterface
from app.modules.permission.schemas import PermissionCreate, PermissionUpdate


class PermissionService:
    """Permission service with repository injected."""

    def __init__(self, repository: PermissionRepositoryInterface):
        self._repository = repository

    async def get_by_id(self, id: int) -> Permission | None:
        return await self._repository.get_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Permission]:
        return await self._repository.get_all(skip=skip, limit=limit)

    async def create(self, data: PermissionCreate) -> Permission:
        existing = await self._repository.get_by_module(data.module)
        if existing:
            raise ValueError("Permission module already exists")
        return await self._repository.create(
            {
                "module": data.module,
                "is_active": data.is_active,
                "permission_lists": [p.model_dump() for p in data.permission_lists],
            }
        )

    async def update(self, perm: Permission, data: PermissionUpdate) -> Permission:
        update_data = data.model_dump(exclude_unset=True)
        if "permission_lists" in update_data and update_data["permission_lists"]:
            update_data["permission_lists"] = [p.model_dump() for p in data.permission_lists]
        return await self._repository.update(perm, update_data)

    async def delete(self, perm: Permission) -> None:
        await self._repository.delete(perm)
