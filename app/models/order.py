from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship

# وضعیت‌های استاندارد انگلیسی جایگزین کدهای عددی (0,1,2)
class OrderStatus(str, Enum):
    PENDING = "pending"       # در انتظار پرداخت
    PAID = "paid"             # پرداخت شده
    PROCESSING = "processing" # در حال پردازش انبار
    SHIPPED = "shipped"       # تحویل پست شد
    DELIVERED = "delivered"   # به مشتری رسید
    CANCELED = "canceled"     # لغو شده

class Order(SQLModel, table=True):
    __tablename__ = "orders"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    
    # مبالغ
    total_amount: Decimal = Field(max_digits=14, decimal_places=0) # جمع اقلام
    discount_amount: Decimal = Field(default=0, max_digits=14, decimal_places=0)
    tax_amount: Decimal = Field(default=0, max_digits=14, decimal_places=0)
    final_amount: Decimal = Field(max_digits=14, decimal_places=0) # مبلغ قابل پرداخت
    
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    payment_method: str = Field(default="online") 
    payment_ref_id: Optional[str] = None # کد پیگیری تراکنش بانکی
    
    shipping_address: str # متن کامل آدرس در لحظه سفارش (Snapshot)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # روابط
    user: "User" = Relationship(back_populates="orders")
    items: List["OrderItem"] = Relationship(back_populates="order")

class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    product_id: int = Field(foreign_key="products.id")
    
    quantity: int
    unit_price: Decimal = Field(max_digits=14, decimal_places=0) # قیمت تکی در لحظه خرید (مهم!)
    original_price: Decimal = Field(default=0, max_digits=14, decimal_places=0)
    discount_amount: Decimal = Field(default=0, max_digits=14, decimal_places=0)
    
    order: Order = Relationship(back_populates="items")
    product: "Product" = Relationship(back_populates="order_items")

    @property
    def product_name(self) -> str:
        return self.product.name if self.product else "Unknown Product"