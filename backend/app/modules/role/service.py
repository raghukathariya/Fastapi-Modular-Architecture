"""Role service - business logic (Single Responsibility)."""
from app.modules.role.models import Role
from app.modules.role.repositories.interface import RoleRepositoryInterface
from app.modules.role.schemas import RoleCreate, RoleUpdate


class RoleService:
    """Role service with repository injected."""

    def __init__(self, repository: RoleRepositoryInterface):
        self._repository = repository

    async def get_by_id(self, id: int) -> Role | None:
        return await self._repository.get_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Role]:
        return await self._repository.get_all(skip=skip, limit=limit)

    async def create(self, data: RoleCreate) -> Role:
        short_code = data.short_code or data.name.upper().replace(" ", "_")
        existing = await self._repository.get_by_short_code(short_code)
        if existing:
            raise ValueError("Role with this short code already exists")
        return await self._repository.create(
            {
                "name": data.name,
                "short_code": short_code,
                "description": data.description,
                "permissions": [p.model_dump() for p in data.permissions],
                "is_active": data.is_active,
                "redirect_after_login": data.redirect_after_login,
            }
        )

    async def update(self, role: Role, data: RoleUpdate) -> Role:
        update_data = data.model_dump(exclude_unset=True)
        if "permissions" in update_data and update_data["permissions"]:
            update_data["permissions"] = [p.model_dump() for p in data.permissions]
        return await self._repository.update(role, update_data)

    async def delete(self, role: Role) -> None:
        await self._repository.delete(role)
