from .common import Province, City
from .audit import AuditLog, ActionType
from .user import (
    User, 
    Address, 
    Role, 
    Permission, 
    UserRoleLink, 
    RolePermissionLink
)
from .product import (
    Product, 
    Category, 
    ProductImage, 
    ProductComment, 
    ProductPriceHistory, 
    ProductDiscount,
    CategorySpecification,   # Added
    ProductSpecificationValue # Added
)
from .inventory import Warehouse, InventoryItem
from .order import Order, OrderItem, OrderStatus
from .content import Post, Banner, ContentType, BannerPosition