from typing import List
from app.repositories.content_repository import ContentRepository
from app.models.content import Post, Banner, ContentType

class ContentService:
    def __init__(self, content_repo: ContentRepository):
        self.content_repo = content_repo

    async def get_posts(self, type: ContentType, limit: int) -> List[Post]:
        return await self.content_repo.get_posts(type, limit)

    async def get_banners(self) -> List[Banner]:
        return await self.content_repo.get_banners()
