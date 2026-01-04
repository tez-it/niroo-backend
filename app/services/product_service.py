from typing import Any, List
from fastapi import HTTPException
from sqlalchemy.future import select
from app.repositories.product_repository import ProductRepository, CategoryRepository
from app.schemas.product import ProductCreate, CategoryCreate, CategorySpecCreate, ProductSpecValueCreate
from app.models.product import Product, Category, CategorySpecification, ProductSpecificationValue

class ProductService:
    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo

    async def get_products(
        self, page: int, size: int, search: str | None = None, category_slug: str | None = None
    ) -> dict:
        return await self.product_repo.search_products(page, size, search, category_slug)

    async def get_product_detail(self, slug: str) -> Product:
        product = await self.product_repo.get_by_slug(slug)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Increment View Count (Business Logic)
        product.view_count += 1
        self.product_repo.db.add(product)
        await self.product_repo.db.commit()
        
        return product

    async def create_product(self, product_in: ProductCreate) -> Product:
        # 1. Create Basic Product (exclude 'specs' as it's a relationship)
        product_data = product_in.model_dump(exclude={"specs"})
        product = Product(**product_data)
        
        self.product_repo.db.add(product)
        await self.product_repo.db.commit()
        await self.product_repo.db.refresh(product)
        
        # 2. Add Specs Values
        if product_in.specs:
            await self.set_product_specs(product.id, product_in.specs)

        # 3. Reload full object
        return await self.get_product_detail(product.slug)

    async def set_product_specs(self, product_id: int, specs: List[ProductSpecValueCreate]):
        """
        Create or Update specification values for a product.
        """
        for spec_in in specs:
            # Check if value exists for this spec_id
            query = select(ProductSpecificationValue).where(
                ProductSpecificationValue.product_id == product_id,
                ProductSpecificationValue.spec_id == spec_in.spec_id
            )
            result = await self.product_repo.db.exec(query)
            existing_val = result.scalars().first()
            
            if existing_val:
                # Update existing
                existing_val.value = spec_in.value
                self.product_repo.db.add(existing_val)
            else:
                # Create new
                new_val = ProductSpecificationValue(
                    product_id=product_id,
                    spec_id=spec_in.spec_id,
                    value=spec_in.value
                )
                self.product_repo.db.add(new_val)
        
        await self.product_repo.db.commit()


class CategoryService:
    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    async def create_category(self, category_in: CategoryCreate) -> Category:
        if await self.category_repo.get_by_slug(category_in.slug):
            raise HTTPException(status_code=400, detail="Category with this slug already exists")
        
        # 1. Create Category
        category_data = category_in.model_dump(exclude={"specifications"})
        category = Category(**category_data)
        
        self.category_repo.db.add(category)
        await self.category_repo.db.commit()
        await self.category_repo.db.refresh(category)

        # 2. Create Spec Definitions
        if category_in.specifications:
            for spec in category_in.specifications:
                await self.add_specification(category.id, spec)

        return await self.category_repo.get(category.id)

    async def add_specification(self, category_id: int, spec_in: CategorySpecCreate) -> CategorySpecification:
        """
        Add a new specification definition to a category.
        """
        # Optional: Check if name already exists for this category to avoid duplicates
        
        db_spec = CategorySpecification(
            category_id=category_id, 
            name=spec_in.name
        )
        self.category_repo.db.add(db_spec)
        await self.category_repo.db.commit()
        await self.category_repo.db.refresh(db_spec)
        return db_spec

    async def get_categories(self) -> list[Category]:
        return await self.category_repo.get_multi(limit=100)