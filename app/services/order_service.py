from decimal import Decimal
from fastapi import HTTPException
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderCreate
from app.models.order import Order, OrderItem, OrderStatus
from app.services.audit_service import AuditService
from app.models.audit import ActionType
from app.models.user import User

class OrderService:
    def __init__(self, order_repo: OrderRepository, product_repo: ProductRepository, audit_service: AuditService):
        self.order_repo = order_repo
        self.product_repo = product_repo
        self.audit_service = audit_service

    async def create_order(self, user: User, order_in: OrderCreate) -> Order:
        total_amount = Decimal(0)
        db_items = []

        # Server-side calculation and validation
        for item in order_in.items:
            product = await self.product_repo.get(item.product_id)
            if not product or not product.is_active:
                raise HTTPException(status_code=400, detail=f"Product {item.product_id} unavailable")
            
            # Simple discount logic
            unit_price = product.price
            
            # Using OrderItem model directly here as it's an internal helper
            # Ideally this could also be verified via OrderItemRepository if complexity grows
            order_item = OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                original_price=product.price,
                unit_price=unit_price,
                discount_amount=0
            )
            db_items.append(order_item)
            
            total_amount += (unit_price * item.quantity)

        # Create Order object
        order = Order(
            user_id=user_id,
            shipping_address=order_in.shipping_address,
            payment_method=order_in.payment_method,
            total_amount=total_amount,
            final_amount=total_amount,
            status=OrderStatus.PENDING,
            items=db_items # SQLAlchemy handles relationship
        )

        # While using repository pattern, 'add' usually expects an object or schema
        # But here we constructed the full object with relationships.
        # Since we have the DB session shared in repo, we can use repo.db or just helper method.
        # But let's stay clean. Our BaseRepository.create expects Schema.
        # But we built the object manually because of complex calculations.
        # So we should probably just add it to the session via repo's internal mechanism or a specific method.
        
        # Let's use the DB session from the repo directly for this complex add, 
        # as generic 'create' might be too simple for nested relationship additions without extra logic.
        # OR we can improve OrderRepository.
        
        # Implementation choice: Add directly via session attached to repo.
        self.order_repo.db.add(order)
        await self.order_repo.db.commit()
        await self.order_repo.db.refresh(order)
        
        # Reload order with items to prevent MissingGreenlet error
        # We need to implement get_by_id with options in repository or just use a query here.
        # Let's add get_by_id_with_items to repository or just use a query if repo is limited.
        # But wait, OrderRepository has get_by_user which loads items.
        # We should add a get_by_id method to OrderRepository that loads items.
        await self.audit_service.log(
            action=ActionType.CREATE,
            entity_name="Order",
            entity_id=str(order.id),
            user=user,
            new_data={"total_amount": float(order.total_amount), "items_count": len(order.items)}
        )
        
        return await self.order_repo.get_by_id(order.id)

    async def get_user_orders(self, user_id: int) -> list[Order]:
        return await self.order_repo.get_by_user(user_id)
