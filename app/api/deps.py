from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.services.audit_service import AuditService

from app.api.deps_db import get_db
from app.core.config import settings
from app.db.session import async_session_factory
from app.models.user import User
from app.schemas.token import TokenPayload

# --- REPOSITORIES (Must be defined first) ---
from app.repositories.user_repository import UserRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository, CategoryRepository # Import
from app.repositories.role_repository import RoleRepository
from app.repositories.permission_repository import PermissionRepository
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.content_repository import ContentRepository

# --- SERVICES ---
from app.services.order_service import OrderService
from app.services.product_service import ProductService, CategoryService # Import
from app.services.user_service import UserService
from app.services.auth_service import AuthService
from app.services.role_service import RoleService
from app.services.permission_service import PermissionService
from app.services.inventory_service import InventoryService
from app.services.content_service import ContentService

# Swagger UI Auth URL
reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)

# =================================================================
# 2. Current User Dependency
# =================================================================
async def get_current_user(
    token: str = Depends(reusable_oauth2),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Decodes JWT and returns the current user.
    Uses 'selectinload' to fetch roles eagerly, preventing 'greenlet_spawn' errors.
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        
        if token_data.sub is None:
             raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
            
    except (JWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )

    # FIX: Use select + selectinload instead of db.get to load roles eagerly
    query = select(User).where(User.id == int(token_data.sub)).options(selectinload(User.roles))
    result = await db.exec(query)
    user = result.scalars().first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    return user

# =================================================================
# 3. Admin Dependency
# =================================================================
async def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Checks if current user has admin role.
    """
    # Now this works because roles are loaded
    is_admin = any(role.name == "admin" for role in current_user.roles)
    if not is_admin:
        raise HTTPException(
            status_code=403, 
            detail="The user doesn't have enough privileges"
        )
    return current_user

# =================================================================
# 4. Service Dependencies (DI)
# =================================================================

# --- REPOSITORIES ---
async def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

async def get_role_repository(db: AsyncSession = Depends(get_db)) -> RoleRepository:
    return RoleRepository(db)

async def get_permission_repository(db: AsyncSession = Depends(get_db)) -> PermissionRepository:
    return PermissionRepository(db)

async def get_order_repository(db: AsyncSession = Depends(get_db)) -> OrderRepository:
    return OrderRepository(db)

async def get_product_repository(db: AsyncSession = Depends(get_db)) -> ProductRepository:
    return ProductRepository(db)

async def get_inventory_repository(db: AsyncSession = Depends(get_db)) -> InventoryRepository:
    return InventoryRepository(db)

async def get_content_repository(db: AsyncSession = Depends(get_db)) -> ContentRepository:
    return ContentRepository(db)

# --- SERVICES ---
async def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
    role_repo: RoleRepository = Depends(get_role_repository),
    db: AsyncSession = Depends(get_db) # Need DB to create AuditService
) -> UserService:
    audit_service = AuditService(db)
    return UserService(user_repo, role_repo, audit_service)

async def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repository)
) -> AuthService:
    return AuthService(user_repo)

async def get_role_service(
    role_repo: RoleRepository = Depends(get_role_repository),
    permission_repo: PermissionRepository = Depends(get_permission_repository),
    db: AsyncSession = Depends(get_db)
) -> RoleService:
    audit_service = AuditService(db)
    return RoleService(role_repo, permission_repo, audit_service)

async def get_permission_service(
    permission_repo: PermissionRepository = Depends(get_permission_repository)
) -> PermissionService:
    return PermissionService(permission_repo)

async def get_order_service(
    order_repo: OrderRepository = Depends(get_order_repository),
    product_repo: ProductRepository = Depends(get_product_repository),
    db: AsyncSession = Depends(get_db)
) -> OrderService:
    audit_service = AuditService(db)
    return OrderService(order_repo, product_repo, audit_service)

async def get_product_service(
    product_repo: ProductRepository = Depends(get_product_repository)
) -> ProductService:
    return ProductService(product_repo)

async def get_inventory_service(
    db: AsyncSession = Depends(get_db)
) -> InventoryService:
    repo = InventoryRepository(db)
    audit = AuditService(db) # Create AuditService instance
    return InventoryService(repo, audit) # Inject it

async def get_content_service(
    db: AsyncSession = Depends(get_db)
) -> ContentService:
    repo = ContentRepository(db)
    return ContentService(repo)


async def get_category_repository(db: AsyncSession = Depends(get_db)) -> CategoryRepository:
    return CategoryRepository(db)

async def get_category_service(
    repo: CategoryRepository = Depends(get_category_repository)
) -> CategoryService:
    return CategoryService(repo)