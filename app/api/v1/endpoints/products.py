from fastapi import APIRouter, Depends, Query, status, HTTPException
from app.api.deps import get_product_service, get_current_admin, get_category_service
from app.schemas.product import (
    ProductRead, 
    ProductDetailRead, 
    ProductCreate, 
    CategoryCreate, 
    CategoryRead,
    CategorySpecCreate,   # New
    CategorySpecRead,     # New
    ProductSpecValueCreate # New
)
from app.schemas.common import PaginatedResponse
from app.services.product_service import ProductService, CategoryService

router = APIRouter()

# ==========================================
# 1. Category Routes
# ==========================================

@router.post("/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_in: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
    current_admin = Depends(get_current_admin)
):
    return await service.create_category(category_in)

@router.post("/categories/{category_id}/specifications", response_model=CategorySpecRead)
async def add_category_specification(
    category_id: int,
    spec_in: CategorySpecCreate,
    service: CategoryService = Depends(get_category_service),
    current_admin = Depends(get_current_admin)
):
    """
    Add a new specification definition (e.g., 'Screen Size') to a category.
    """
    return await service.add_specification(category_id, spec_in)

@router.get("/categories", response_model=list[CategoryRead])
async def get_categories(
    service: CategoryService = Depends(get_category_service)
):
    return await service.get_categories()

# ==========================================
# 2. Product Routes
# ==========================================

@router.get("/", response_model=PaginatedResponse[ProductRead])
async def read_products(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: str | None = None,
    category_slug: str | None = None,
    service: ProductService = Depends(get_product_service)
):
    return await service.get_products(page, size, search, category_slug)

@router.post("/", response_model=ProductDetailRead, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_in: ProductCreate, 
    service: ProductService = Depends(get_product_service),
    current_admin=Depends(get_current_admin)
):
    return await service.create_product(product_in)

@router.post("/{product_id}/specifications", response_model=ProductDetailRead)
async def update_product_specifications(
    product_id: int,
    specs: list[ProductSpecValueCreate],
    service: ProductService = Depends(get_product_service),
    current_admin = Depends(get_current_admin)
):
    """
    Set or update specification values (e.g., '15 inch') for a product.
    Returns the updated product details.
    """
    await service.set_product_specs(product_id, specs)
    
    # Fetch and return the updated product to show the new specs
    # We need to find the slug or just implement get_by_id in service
    # For now, let's assume we can fetch by ID in service or repository
    # But get_product_detail uses slug. Let's rely on repo.
    
    product = await service.product_repo.get(product_id)
    if not product:
         raise HTTPException(status_code=404, detail="Product not found")
    
    # We return the detail view which needs re-fetching with relationships (specs)
    return await service.get_product_detail(product.slug)

@router.get("/{slug}", response_model=ProductDetailRead)
async def read_product_detail(
    slug: str, 
    service: ProductService = Depends(get_product_service)
):
    return await service.get_product_detail(slug)