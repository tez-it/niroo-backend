from typing import List
from fastapi import APIRouter, Depends, HTTPException
from app.api import deps
from app.models.user import User, Permission
from app.schemas.role import Role, RoleCreate, RoleUpdate
from app.services.role_service import RoleService
from app.services.permission_service import PermissionService

router = APIRouter()

@router.post("/", response_model=Role, status_code=201)
async def create_role(
    role_in: RoleCreate,
    service: RoleService = Depends(deps.get_role_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Create a new role.
    """
    return await service.create_role(role_in)

@router.get("/", response_model=List[Role])
async def read_roles(
    service: RoleService = Depends(deps.get_role_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Retrieve all roles.
    """
    return await service.get_roles()

@router.get("/{role_id}", response_model=Role)
async def read_role(
    role_id: int,
    service: RoleService = Depends(deps.get_role_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Retrieve a specific role by id.
    """
    return await service.get_role(role_id)

@router.put("/{role_id}", response_model=Role)
async def update_role(
    role_id: int,
    role_in: RoleUpdate,
    service: RoleService = Depends(deps.get_role_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Update a role.
    """
    return await service.update_role(role_id, role_in)

@router.delete("/{role_id}", status_code=204)
async def delete_role(
    role_id: int,
    service: RoleService = Depends(deps.get_role_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Delete a role.
    """
    await service.delete_role(role_id)
    return 

@router.post("/{role_id}/permissions/{permission_id}", response_model=Role)
async def assign_permission_to_role(
    role_id: int,
    permission_id: int,
    role_service: RoleService = Depends(deps.get_role_service),
    permission_service: PermissionService = Depends(deps.get_permission_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Assign a permission to a role.
    """
    role = await role_service.get_role(role_id)
    permission = await permission_service.get_permission(permission_id)
    return await role_service.assign_permission_to_role(role, permission)
