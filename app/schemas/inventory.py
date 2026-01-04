from typing import Optional
from pydantic import BaseModel, ConfigDict

class WarehouseBase(BaseModel):
    name: str
    location: Optional[str] = None

class WarehouseCreate(WarehouseBase):
    pass

class WarehouseRead(WarehouseBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# برای آپدیت موجودی توسط انباردار
class InventoryUpdate(BaseModel):
    product_id: int
    quantity: int # مقدار جدید موجودی