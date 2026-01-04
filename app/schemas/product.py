from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator

# --- SPEC SCHEMAS ---
class CategorySpecCreate(BaseModel):
    name: str

class CategorySpecRead(BaseModel):
    id: int
    name: str
    model_config = ConfigDict(from_attributes=True)

class ProductSpecValueCreate(BaseModel):
    spec_id: int
    value: str

class ProductSpecValueRead(BaseModel):
    spec_name: str
    value: str
    model_config = ConfigDict(from_attributes=True)

# --- Category Schemas ---
class CategoryBase(BaseModel):
    title: str
    slug: str
    parent_id: Optional[int] = None

class CategoryCreate(CategoryBase):
    # Pass list of spec names to create definitions
    specifications: List[CategorySpecCreate] = []

class CategoryRead(CategoryBase):
    id: int
    children: List["CategoryRead"] = [] 
    specifications: List[CategorySpecRead] = [] # Show available specs
    model_config = ConfigDict(from_attributes=True)

class CategoryUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    parent_id: Optional[int] = None

# --- Product Schemas ---
class ProductImageRead(BaseModel):
    id: int
    image_url: str
    is_main: bool
    model_config = ConfigDict(from_attributes=True)

class ProductBase(BaseModel):
    name: str
    slug: str
    sku: Optional[str] = None
    short_description: Optional[str] = None
    price: Decimal = Field(ge=0)
    is_active: bool = True
    category_id: Optional[int] = None

    @field_validator('slug')
    def slug_must_be_lowercase(cls, v):
        if v:
            return v.lower().replace(" ", "-")
        return v

class ProductCreate(ProductBase):
    description: Optional[str] = None 
    old_price: Optional[Decimal] = None
    # Pass list of values
    specs: List[ProductSpecValueCreate] = [] 

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Optional[Decimal] = None
    old_price: Optional[Decimal] = None
    is_active: Optional[bool] = None
    category_id: Optional[int] = None

class ProductRead(ProductBase):
    id: int
    old_price: Optional[Decimal] = None
    view_count: int
    main_image: Optional[str] = None 
    model_config = ConfigDict(from_attributes=True)

class ProductDetailRead(ProductRead):
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    images: List[ProductImageRead] = []
    category: Optional[CategoryRead] = None
    # Show values with names
    specs: List[ProductSpecValueRead] = []