from fastapi import APIRouter, Depends
from app.api.deps import get_current_admin, get_inventory_service
from app.schemas.inventory import WarehouseRead, InventoryUpdate, WarehouseCreate
from app.services.inventory_service import InventoryService
from app.models.user import User

router = APIRouter()

@router.get("/warehouses", response_model=list[WarehouseRead])
async def get_warehouses(
    service: InventoryService = Depends(get_inventory_service),
    current_admin: User = Depends(get_current_admin)
):
    return await service.get_warehouses()

@router.post("/warehouses", response_model=WarehouseRead, status_code=201)
async def create_warehouse(
    warehouse_in: WarehouseCreate,
    service: InventoryService = Depends(get_inventory_service),
    current_admin: User = Depends(get_current_admin)
):
    """
    Create a new warehouse (Admin only).
    """
    # Pass 'user=current_admin' for audit logging
    return await service.create_warehouse(warehouse_in, user=current_admin)

@router.post("/update-stock", dependencies=[Depends(get_current_admin)])
async def update_stock(
    inventory_in: InventoryUpdate,
    warehouse_id: int,
    service: InventoryService = Depends(get_inventory_service),
    current_admin: User = Depends(get_current_admin)
):
    # Pass 'user=current_admin' for audit logging
    return await service.update_stock(warehouse_id, inventory_in, user=current_admin)