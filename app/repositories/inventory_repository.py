from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.models.inventory import InventoryItem, Warehouse
from app.schemas.inventory import InventoryUpdate, WarehouseCreate # Added WarehouseCreate

class InventoryRepository(BaseRepository[InventoryItem, InventoryUpdate, InventoryUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(InventoryItem, db)

    async def get_item(self, warehouse_id: int, product_id: int) -> Optional[InventoryItem]:
        query = select(InventoryItem).where(
            InventoryItem.warehouse_id == warehouse_id,
            InventoryItem.product_id == product_id
        )
        result = await self.db.exec(query)
        return result.scalars().first()

    async def get_warehouses(self) -> list[Warehouse]:
        # Helper for Warehouse simple lookup
        result = await self.db.exec(select(Warehouse))
        return result.all()

    async def create_warehouse(self, warehouse_in: WarehouseCreate) -> Warehouse:
        db_obj = Warehouse.model_validate(warehouse_in)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj