from typing import Optional
from fastapi import HTTPException
from app.repositories.user_repository import UserRepository
from app.repositories.role_repository import RoleRepository
from app.services.audit_service import AuditService
from app.models.audit import ActionType
from app.schemas.user import UserCreate
from app.models.user import User, Role
from app.core.security import get_password_hash

class UserService:
    # Inject audit_service
    def __init__(self, user_repo: UserRepository, role_repo: RoleRepository, audit_service: AuditService):
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.audit_service = audit_service

    async def create_user(self, user_in: UserCreate) -> User:
        if await self.user_repo.get_by_username(user_in.username):
            raise HTTPException(status_code=400, detail="Username already registered")
        
        db_obj = User(
            username=user_in.username,
            email=user_in.email,
            full_name=user_in.full_name,
            hashed_password=get_password_hash(user_in.password),
        )
        
        default_role = await self.role_repo.get_by_name("customer")
        if default_role:
             db_obj.roles.append(default_role)

        # 1. Commit the new user
        self.user_repo.db.add(db_obj)
        await self.user_repo.db.commit()
        await self.user_repo.db.refresh(db_obj)

        # 2. Log the action
        await self.audit_service.log(
            action=ActionType.CREATE,
            entity_name="User",
            entity_id=str(db_obj.id),
            user=db_obj, 
            new_data={"username": db_obj.username, "email": db_obj.email}
        )
        
        # 3. FIX: Commit again to save the log!
        await self.audit_service.db.commit()
        
        return db_obj

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        return await self.user_repo.get(user_id)

    async def assign_role_to_user(self, user: User, role: Role, admin_user: User) -> User:
        user.roles.append(role)
        
        # 1. Commit role assignment
        self.user_repo.db.add(user)
        await self.user_repo.db.commit()
        await self.user_repo.db.refresh(user)
        
        # 2. Log the action
        await self.audit_service.log(
            action=ActionType.UPDATE,
            entity_name="User",
            entity_id=str(user.id),
            user=admin_user,
            new_data={"role_added": role.name, "target_user": user.username}
        )
        
        # 3. FIX: Commit again to save the log!
        await self.audit_service.db.commit()
        
        return user