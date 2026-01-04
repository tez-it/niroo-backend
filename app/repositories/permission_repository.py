from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.models.user import Permission
from app.schemas.permission import PermissionCreate, PermissionUpdate

class PermissionRepository(BaseRepository[Permission, PermissionCreate, PermissionUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Permission, db)

    async def get_by_name(self, name: str) -> Optional[Permission]:
        query = select(Permission).where(Permission.name == name)
        result = await self.db.exec(query)
        return result.scalars().first()
