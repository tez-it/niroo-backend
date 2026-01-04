from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.models.content import Post, Banner, ContentType
from app.schemas.content import PostCreate, BannerCreate

class ContentRepository(BaseRepository):
    def __init__(self, db: AsyncSession):
        self.db = db
        # We can inherit generic repo if we want, but Content handles multiple models (Post, Banner)
        # So maybe just simple repo methods.
    
    async def get_posts(self, type: ContentType, limit: int) -> List[Post]:
        query = (
            select(Post)
            .where(Post.type == type, Post.is_published == True)
            .order_by(Post.created_at.desc())
            .limit(limit)
        )
        result = await self.db.exec(query)
        return result.all()

    async def get_banners(self) -> List[Banner]:
        result = await self.db.exec(select(Banner).where(Banner.is_active == True))
        return result.all()
