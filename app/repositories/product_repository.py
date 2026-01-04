from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, defer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.repositories.base import BaseRepository
from app.models.product import Product, Category, ProductImage, ProductSpecificationValue
from app.schemas.product import ProductCreate, ProductUpdate, CategoryCreate, CategoryUpdate

class ProductRepository(BaseRepository[Product, ProductCreate, ProductUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Product, db)

    async def get_by_slug(self, slug: str) -> Product | None:
        query = (
            select(Product)
            .where(Product.slug == slug)
            .options(
                selectinload(Product.images),
                
                # --- FIX: Load BOTH children AND specifications for the category ---
                selectinload(Product.category).selectinload(Category.children),
                selectinload(Product.category).selectinload(Category.specifications), 
                
                # Load product's own spec values and their definitions
                selectinload(Product.specs).selectinload(ProductSpecificationValue.specification),
                
                selectinload(Product.comments)
            )
        )
        result = await self.db.exec(query)
        return result.scalars().first()

    async def search_products(self, page: int, size: int, search: str | None = None, category_slug: str | None = None) -> dict:
        skip = (page - 1) * size
        query = select(Product).where(Product.is_active == True)

        if search:
            query = query.where(Product.name.contains(search))
        
        if category_slug:
            cat_res = await self.db.exec(select(Category.id).where(Category.slug == category_slug))
            cat_id = cat_res.scalar_one_or_none()
            if cat_id:
                query = query.where(Product.category_id == cat_id)

        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query) or 0

        query = (
            query
            .options(selectinload(Product.images))
            .options(defer(Product.description))
            .order_by(Product.created_at.desc())
            .offset(skip)
            .limit(size)
        )
        result = await self.db.exec(query)
        items = result.scalars().all()

        return {"total": total, "page": page, "size": size, "items": items}

class CategoryRepository(BaseRepository[Category, CategoryCreate, CategoryUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Category, db)

    async def get_multi(self, skip: int = 0, limit: int = 100) -> List[Category]:
        query = (
            select(Category)
            .options(selectinload(Category.children))
            .options(selectinload(Category.specifications))
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.exec(query)
        return result.scalars().all()

    async def get(self, id: int) -> Optional[Category]:
        query = (
            select(Category)
            .where(Category.id == id)
            .options(selectinload(Category.children))
            .options(selectinload(Category.specifications))
        )
        result = await self.db.exec(query)
        return result.scalars().first()

    async def get_by_slug(self, slug: str) -> Optional[Category]:
        query = (
            select(Category)
            .where(Category.slug == slug)
            .options(selectinload(Category.children))
            .options(selectinload(Category.specifications))
        )
        result = await self.db.exec(query)
        return result.scalars().first()