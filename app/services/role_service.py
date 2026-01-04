from typing import List
from fastapi import HTTPException
from app.repositories.role_repository import RoleRepository
from app.repositories.permission_repository import PermissionRepository
from app.schemas.role import RoleCreate, RoleUpdate
from app.models.user import Role, Permission, User
from app.services.audit_service import AuditService
from app.models.audit import ActionType

class RoleService:
    def __init__(self, role_repo: RoleRepository, permission_repo: PermissionRepository, audit_service: AuditService):
        self.role_repo = role_repo
        self.permission_repo = permission_repo
        self.audit_service = audit_service

    async def create_role(self, role_in: RoleCreate, current_user: User) -> Role:
        if await self.role_repo.get_by_name(role_in.name):
            raise HTTPException(status_code=400, detail="Role already exists")
        
        role = await self.role_repo.create(role_in)
        
        await self.audit_service.log(
            action=ActionType.CREATE,
            entity_name="Role",
            entity_id=str(role.id),
            user=current_user,
            new_data=role_in.model_dump()
        )
        return role

    async def get_roles(self) -> List[Role]:
        return await self.role_repo.get_all()

    async def get_role(self, role_id: int) -> Role:
        role = await self.role_repo.get(role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        return role

    async def update_role(self, role_id: int, role_in: RoleUpdate) -> Role:
        role = await self.get_role(role_id)
        return await self.role_repo.update(role, role_in)

    async def delete_role(self, role_id: int):
        role = await self.get_role(role_id)
        await self.role_repo.delete(role)
        
    async def assign_permission_to_role(self, role: Role, permission: Permission, current_user: User) -> Role:
        role.permissions.append(permission)
        self.role_repo.db.add(role)
        await self.role_repo.db.commit()
        
        await self.audit_service.log(
            action=ActionType.UPDATE,
            entity_name="Role",
            entity_id=str(role.id),
            user=current_user,
            new_data={"permission_added": permission.name, "role": role.name}
        )
        return role
