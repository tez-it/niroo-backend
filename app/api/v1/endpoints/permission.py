from typing import List
from fastapi import APIRouter, Depends, HTTPException
from app.api import deps
from app.models.user import User
from app.schemas.permission import Permission, PermissionCreate, PermissionUpdate
from app.services.permission_service import PermissionService

router = APIRouter()

@router.post("/", response_model=Permission, status_code=201)
async def create_permission(
    permission_in: PermissionCreate,
    service: PermissionService = Depends(deps.get_permission_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Create a new permission.
    """
    return await service.create_permission(permission_in)

@router.get("/", response_model=List[Permission])
async def read_permissions(
    service: PermissionService = Depends(deps.get_permission_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Retrieve all permissions.
    """
    return await service.get_permissions()

@router.get("/{permission_id}", response_model=Permission)
async def read_permission(
    permission_id: int,
    service: PermissionService = Depends(deps.get_permission_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Retrieve a specific permission by id.
    """
    return await service.get_permission(permission_id)

@router.put("/{permission_id}", response_model=Permission)
async def update_permission(
    permission_id: int,
    permission_in: PermissionUpdate,
    service: PermissionService = Depends(deps.get_permission_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Update a permission.
    """
    return await service.update_permission(permission_id, permission_in)

@router.delete("/{permission_id}", status_code=204)
async def delete_permission(
    permission_id: int,
    service: PermissionService = Depends(deps.get_permission_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Delete a permission.
    """
    await service.delete_permission(permission_id)
    return
