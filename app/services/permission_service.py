from typing import List
from fastapi import HTTPException
from app.repositories.permission_repository import PermissionRepository
from app.schemas.permission import PermissionCreate, PermissionUpdate
from app.models.user import Permission

class PermissionService:
    def __init__(self, permission_repo: PermissionRepository):
        self.permission_repo = permission_repo

    async def create_permission(self, permission_in: PermissionCreate) -> Permission:
        if await self.permission_repo.get_by_name(permission_in.name):
            raise HTTPException(status_code=400, detail="Permission already exists")
        return await self.permission_repo.create(permission_in)

    async def get_permissions(self) -> List[Permission]:
        return await self.permission_repo.get_all()

    async def get_permission(self, permission_id: int) -> Permission:
        permission = await self.permission_repo.get(permission_id)
        if not permission:
            raise HTTPException(status_code=404, detail="Permission not found")
        return permission

    async def update_permission(self, permission_id: int, permission_in: PermissionUpdate) -> Permission:
        permission = await self.get_permission(permission_id)
        return await self.permission_repo.update(permission, permission_in)

    async def delete_permission(self, permission_id: int):
        permission = await self.get_permission(permission_id)
        await self.permission_repo.delete(permission)
