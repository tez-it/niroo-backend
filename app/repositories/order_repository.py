from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.models.order import Order, OrderItem
from app.schemas.order import OrderCreate, OrderCreate as OrderUpdate # Using same schema for update for now

class OrderRepository(BaseRepository[Order, OrderCreate, OrderUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Order, db)

    async def get_by_user(self, user_id: int) -> List[Order]:
        query = (
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc())
        )
        result = await self.db.exec(query)
        return result.all()
    
    async def get_by_id(self, id: int) -> Order | None:
        query = (
            select(Order)
            .where(Order.id == id)
            .options(selectinload(Order.items))
        )
        result = await self.db.exec(query)
        return result.scalars().first()

    # Custom method to add items which is specific to Order
    def add_item(self, item: OrderItem):
        self.db.add(item)
