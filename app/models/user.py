from typing import List, Optional
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

# --- Dynamic Roles and Permissions ---

class RolePermissionLink(SQLModel, table=True):
    __tablename__ = "role_permission_link"
    role_id: Optional[int] = Field(default=None, foreign_key="roles.id", primary_key=True)
    permission_id: Optional[int] = Field(default=None, foreign_key="permissions.id", primary_key=True)

class Permission(SQLModel, table=True):
    __tablename__ = "permissions"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)
    description: Optional[str] = None
    
    roles: List["Role"] = Relationship(back_populates="permissions", link_model=RolePermissionLink)

# --- DEFINED BEFORE ROLE TO FIX INSPECTION ERROR ---
class UserRoleLink(SQLModel, table=True):
    __tablename__ = "user_role_link"
    user_id: Optional[int] = Field(default=None, foreign_key="users.id", primary_key=True)
    role_id: Optional[int] = Field(default=None, foreign_key="roles.id", primary_key=True)

class Role(SQLModel, table=True):
    __tablename__ = "roles"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)
    description: Optional[str] = None
    
    # link_model is passed as the class directly
    users: List["User"] = Relationship(back_populates="roles", link_model=UserRoleLink)
    permissions: List[Permission] = Relationship(back_populates="roles", link_model=RolePermissionLink)

class User(SQLModel, table=True):
    __tablename__ = "users"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    email: Optional[str] = Field(default=None, index=True)
    hashed_password: str
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Wallet and Points
    loyalty_points: int = Field(default=0)
    wallet_balance: int = Field(default=0)

    # Relationships
    addresses: List["Address"] = Relationship(back_populates="user")
    orders: List["Order"] = Relationship(back_populates="user")
    comments: List["ProductComment"] = Relationship(back_populates="user")
    roles: List[Role] = Relationship(back_populates="users", link_model=UserRoleLink)

class Address(SQLModel, table=True):
    __tablename__ = "addresses"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    city_id: int = Field(foreign_key="cities.id")
    
    postal_code: str
    full_address: str
    receiver_name: str
    receiver_phone: str
    
    user: User = Relationship(back_populates="addresses")