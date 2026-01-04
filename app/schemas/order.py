from typing import List, Optional
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models.order import OrderStatus

# --- Input: سبد خرید کاربر ---
class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    shipping_address: str
    payment_method: str = "online"
    items: List[OrderItemCreate]

# --- Output: نمایش به کاربر ---
class OrderItemRead(BaseModel):
    product_id: int
    product_name: str # این فیلد باید در سرویس پر شود (یا با SQL join)
    quantity: int
    unit_price: Decimal    # قیمت نهایی خرید
    original_price: Decimal
    discount_amount: Decimal
    
    model_config = ConfigDict(from_attributes=True)

class OrderRead(BaseModel):
    id: int
    user_id: int
    status: OrderStatus
    
    total_amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal
    
    tracking_code: Optional[str] = None
    created_at: datetime
    shipping_address: str
    
    # اقلام فاکتور
    items: List[OrderItemRead] = []

    model_config = ConfigDict(from_attributes=True)