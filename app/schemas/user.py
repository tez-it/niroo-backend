from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict
# REMOVED import of UserRole
# from app.models.user import UserRole 

# --- Base ---
class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: bool = True

# --- Input: Create ---
class UserCreate(UserBase):
    password: str = Field(min_length=6, description="رمز عبور باید حداقل ۶ کاراکتر باشد")
    # REMOVED role field (default role is assigned in UserService)

# --- Input: Update ---
class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None

# --- Output: Read ---
class UserRead(UserBase):
    id: int
    # REMOVED role: UserRole 
    # You can add 'roles' list here later if you create a RoleRead schema
    loyalty_points: int
    wallet_balance: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# --- Address Schema ---
class AddressBase(BaseModel):
    city_id: int
    postal_code: str
    full_address: str
    receiver_name: str
    receiver_phone: str

class AddressCreate(AddressBase):
    pass

class AddressRead(AddressBase):
    id: int
    model_config = ConfigDict(from_attributes=True)