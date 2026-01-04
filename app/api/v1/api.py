from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, products, orders, inventory, content, role, permission

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(products.router, prefix="/products", tags=["Products"])
api_router.include_router(orders.router, prefix="/orders", tags=["Orders"])
api_router.include_router(inventory.router, prefix="/inventory", tags=["Inventory"])
api_router.include_router(content.router, prefix="/content", tags=["Content"])
api_router.include_router(role.router, prefix="/roles", tags=["Roles"])
api_router.include_router(permission.router, prefix="/permissions", tags=["Permissions"])