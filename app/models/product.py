from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from sqlmodel import SQLModel, Field, Relationship

# --- NEW: Category Specs Definition (e.g., "Screen Size", "Color") ---
class CategorySpecification(SQLModel, table=True):
    __tablename__ = "category_specifications"
    id: Optional[int] = Field(default=None, primary_key=True)
    category_id: int = Field(foreign_key="categories.id")
    name: str
    
    category: "Category" = Relationship(back_populates="specifications")
    values: List["ProductSpecificationValue"] = Relationship(back_populates="specification")

# --- NEW: Product Spec Values (e.g., "15 inch", "Red") ---
class ProductSpecificationValue(SQLModel, table=True):
    __tablename__ = "product_specification_values"
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="products.id")
    spec_id: int = Field(foreign_key="category_specifications.id")
    value: str
    
    product: "Product" = Relationship(back_populates="specs")
    specification: CategorySpecification = Relationship(back_populates="values")

    @property
    def spec_name(self) -> str:
        # Helper property for Pydantic serialization
        return self.specification.name if self.specification else ""

# --- Categories ---
class Category(SQLModel, table=True):
    __tablename__ = "categories"
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    slug: str = Field(unique=True, index=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="categories.id")
    
    children: List["Category"] = Relationship(sa_relationship_kwargs={"remote_side": "Category.parent_id"})
    products: List["Product"] = Relationship(back_populates="category")
    
    # NEW: Relationship to specs
    specifications: List[CategorySpecification] = Relationship(back_populates="category")

# --- Price History ---
class ProductPriceHistory(SQLModel, table=True):
    __tablename__ = "product_price_history"
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="products.id")
    price: Decimal = Field(max_digits=14, decimal_places=0)
    old_price: Optional[Decimal] = Field(default=None, max_digits=14, decimal_places=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    changed_by_user_id: Optional[int] = Field(default=None)
    product: "Product" = Relationship(back_populates="price_history")

# --- Discounts ---
class ProductDiscount(SQLModel, table=True):
    __tablename__ = "product_discounts"
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="products.id")
    name: str
    percent: int = Field(ge=0, le=100)
    start_date: datetime
    end_date: datetime
    is_active: bool = Field(default=True)
    product: "Product" = Relationship(back_populates="discounts")

# --- Product ---
class Product(SQLModel, table=True):
    __tablename__ = "products"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    category_id: Optional[int] = Field(default=None, foreign_key="categories.id")
    
    name: str
    slug: str = Field(unique=True, index=True)
    sku: Optional[str] = None
    description: Optional[str] = None
    
    price: Decimal = Field(default=0, max_digits=14, decimal_places=0)
    old_price: Optional[Decimal] = None
    
    is_active: bool = Field(default=True)
    view_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    category: Optional[Category] = Relationship(back_populates="products")
    images: List["ProductImage"] = Relationship(back_populates="product")
    comments: List["ProductComment"] = Relationship(back_populates="product")
    price_history: List["ProductPriceHistory"] = Relationship(back_populates="product")
    discounts: List["ProductDiscount"] = Relationship(back_populates="product")
    inventory_items: List["InventoryItem"] = Relationship(back_populates="product")
    order_items: List["OrderItem"] = Relationship(back_populates="product")
    
    # NEW: Relationship to spec values
    specs: List[ProductSpecificationValue] = Relationship(back_populates="product")

# --- Images & Comments ---
class ProductImage(SQLModel, table=True):
    __tablename__ = "product_images"
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="products.id")
    image_url: str
    is_main: bool = Field(default=False)
    product: Product = Relationship(back_populates="images")

class ProductComment(SQLModel, table=True):
    __tablename__ = "product_comments"
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="products.id")
    user_id: int = Field(foreign_key="users.id")
    content: str
    is_approved: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    product: Product = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="comments")