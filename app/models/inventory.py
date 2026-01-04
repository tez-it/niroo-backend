from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship

class Warehouse(SQLModel, table=True):
    __tablename__ = "warehouses"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    location: Optional[str] = None
    items: List["InventoryItem"] = Relationship(back_populates="warehouse")

class InventoryItem(SQLModel, table=True):
    __tablename__ = "inventory_items"
    id: Optional[int] = Field(default=None, primary_key=True)
    warehouse_id: int = Field(foreign_key="warehouses.id")
    product_id: int = Field(foreign_key="products.id")
    
    quantity: int = Field(default=0)
    
    warehouse: Warehouse = Relationship(back_populates="items")
    product: "Product" = Relationship(back_populates="inventory_items")