from fastapi import APIRouter, Depends
from app.api import deps
from app.models.user import User, Role
from app.schemas.user import UserRead
from app.services.user_service import UserService
from app.services.role_service import RoleService

router = APIRouter()

@router.get("/me", response_model=UserRead)
async def read_user_me(
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get current user profile
    """
    return current_user

@router.post("/{user_id}/roles/{role_id}", response_model=UserRead)
async def assign_role_to_user(
    user_id: int,
    role_id: int,
    user_service: UserService = Depends(deps.get_user_service),
    role_service: RoleService = Depends(deps.get_role_service),
    current_user: User = Depends(deps.get_current_admin),
):
    """
    Assign a role to a user.
    """
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    role = await role_service.get_role(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    return await user_service.assign_role_to_user(user, role)