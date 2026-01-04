from app.repositories.inventory_repository import InventoryRepository
from app.services.audit_service import AuditService
from app.models.inventory import InventoryItem, Warehouse
from app.schemas.inventory import InventoryUpdate, WarehouseCreate
from app.models.audit import ActionType
from app.models.user import User

class InventoryService:
    def __init__(self, inventory_repo: InventoryRepository, audit_service: AuditService):
        self.inventory_repo = inventory_repo
        self.audit_service = audit_service

    async def get_warehouses(self) -> list[Warehouse]:
        return await self.inventory_repo.get_warehouses()

    async def create_warehouse(self, warehouse_in: WarehouseCreate, user: User) -> Warehouse:
        # 1. Create the warehouse
        warehouse = await self.inventory_repo.create_warehouse(warehouse_in)
        
        # 2. Log the action
        await self.audit_service.log(
            action=ActionType.CREATE,
            entity_name="Warehouse",
            entity_id=str(warehouse.id),
            user=user,
            new_data=warehouse_in.model_dump()
        )
        
        return warehouse

    async def update_stock(self, warehouse_id: int, inventory_in: InventoryUpdate, user: User) -> dict:
        # Get old item for logging diffs (optional but good)
        old_item = await self.inventory_repo.get_item(warehouse_id, inventory_in.product_id)
        old_qty = old_item.quantity if old_item else 0
        
        # Update stock
        result = await self.inventory_repo.update_stock_item(warehouse_id, inventory_in) # Assuming repository has this or similar logic
        # Note: using your existing logic inline:
        if old_item:
            old_item.quantity = inventory_in.quantity
            self.inventory_repo.db.add(old_item)
        else:
            old_item = InventoryItem(
                warehouse_id=warehouse_id,
                product_id=inventory_in.product_id,
                quantity=inventory_in.quantity
            )
            self.inventory_repo.db.add(old_item)
            
        await self.inventory_repo.db.commit()
        await self.inventory_repo.db.refresh(old_item)

        # Log the update
        await self.audit_service.log(
            action=ActionType.UPDATE,
            entity_name="InventoryItem",
            entity_id=f"{warehouse_id}-{inventory_in.product_id}",
            user=user,
            old_data={"quantity": old_qty},
            new_data={"quantity": inventory_in.quantity}
        )
        
        return {"message": "Stock updated successfully", "new_quantity": old_item.quantity}