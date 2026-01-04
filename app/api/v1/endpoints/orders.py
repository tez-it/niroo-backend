from fastapi import APIRouter, Depends
from app.api.deps import get_current_user, get_order_service
from app.models.user import User
from app.schemas.order import OrderCreate, OrderRead
from app.services.order_service import OrderService

router = APIRouter()

@router.post("/", response_model=OrderRead)
async def create_order(
    order_in: OrderCreate,
    current_user: User = Depends(get_current_user),
    service: OrderService = Depends(get_order_service)
):
    return await service.create_order(user_id=current_user.id, order_in=order_in)

@router.get("/my-orders", response_model=list[OrderRead])
async def read_my_orders(
    current_user: User = Depends(get_current_user),
    service: OrderService = Depends(get_order_service)
):
    return await service.get_user_orders(user_id=current_user.id)