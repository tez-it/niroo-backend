import asyncio
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.db.session import async_session_factory
from app.models.user import Role, Permission, User
from app.core.security import get_password_hash

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def create_roles(db: AsyncSession):
    """Create basic roles if they don't exist."""
    roles_to_create = [
        {"name": "admin", "description": "Administrator role with full access"},
        {"name": "customer", "description": "Default role for new users"},
        {"name": "dealer", "description": "Dealer role with special permissions"},
    ]
    
    created_roles = {}
    
    for role_data in roles_to_create:
        result = await db.exec(select(Role).where(Role.name == role_data["name"]))
        role = result.scalars().first()
        
        if not role:
            role = Role(**role_data)
            db.add(role)
            await db.commit()
            await db.refresh(role)
            logger.info(f"Role '{role.name}' created.")
        else:
            logger.info(f"Role '{role.name}' already exists.")
            
        created_roles[role.name] = role
        
    return created_roles

async def create_permissions(db: AsyncSession):
    """Create basic permissions if they don't exist."""
    perms_to_create = [
        {"name": "manage_users", "description": "Can manage users"},
        {"name": "manage_roles", "description": "Can manage roles"},
        {"name": "manage_products", "description": "Can manage products"},
    ]
    
    created_perms = {}

    for perm_data in perms_to_create:
        result = await db.exec(select(Permission).where(Permission.name == perm_data["name"]))
        perm = result.scalars().first()
        
        if not perm:
            perm = Permission(**perm_data)
            db.add(perm)
            await db.commit()
            await db.refresh(perm)
            logger.info(f"Permission '{perm.name}' created.")
        else:
            logger.info(f"Permission '{perm.name}' already exists.")
            
        created_perms[perm.name] = perm
        
    return created_perms

async def assign_permissions(db: AsyncSession, admin_role: Role, permissions: dict):
    """Assign all permissions to the admin role."""
    # Reload admin_role with permissions to ensure we don't get lazy load errors
    result = await db.exec(
        select(Role)
        .where(Role.id == admin_role.id)
        .options(selectinload(Role.permissions))
    )
    admin_role = result.scalars().first()
    
    current_perm_names = {p.name for p in admin_role.permissions}
    
    for perm_name, perm_obj in permissions.items():
        if perm_name not in current_perm_names:
            admin_role.permissions.append(perm_obj)
            logger.info(f"Permission '{perm_name}' assigned to Admin.")
    
    db.add(admin_role)
    await db.commit()

async def create_superuser(db: AsyncSession, admin_role: Role):
    """Create a default superuser 'admin' with password 'admin'."""
    # Check if user already exists
    result = await db.exec(select(User).where(User.username == "admin"))
    user = result.scalars().first()

    if not user:
        # Create user
        user = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("admin"),
            full_name="System Administrator",
            is_active=True,
            roles=[admin_role]  # Assign the admin role immediately
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        logger.info("Superuser 'admin' created successfully.")
    else:
        logger.info("Superuser 'admin' already exists.")
        
        # Ensure existing admin has the admin role
        # We need to load roles to check
        result = await db.exec(
            select(User)
            .where(User.id == user.id)
            .options(selectinload(User.roles))
        )
        user = result.scalars().first()
        
        role_names = {r.name for r in user.roles}
        if "admin" not in role_names:
            user.roles.append(admin_role)
            db.add(user)
            await db.commit()
            logger.info("Assigned 'admin' role to existing 'admin' user.")

async def seed_data():
    logger.info("Seeding initial data...")
    
    async with async_session_factory() as db:
        try:
            # 1. Create Roles
            roles = await create_roles(db)
            
            # 2. Create Permissions
            perms = await create_permissions(db)
            
            # 3. Assign Permissions to Admin Role
            if "admin" in roles:
                await assign_permissions(db, roles["admin"], perms)
                
                # 4. Create Superuser (admin/admin)
                await create_superuser(db, roles["admin"])
            
            logger.info("Seeding completed successfully.")
            
        except Exception as e:
            logger.error(f"Seeding failed: {e}")
            raise

if __name__ == "__main__":
    asyncio.run(seed_data())