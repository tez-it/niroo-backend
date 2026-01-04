from fastapi import APIRouter, Depends
from app.api.deps import get_content_service
from app.models.content import ContentType
from app.schemas.content import PostRead, BannerRead
from app.services.content_service import ContentService

router = APIRouter()

@router.get("/posts", response_model=list[PostRead])
async def read_posts(
    type: ContentType = ContentType.NEWS,
    limit: int = 10,
    service: ContentService = Depends(get_content_service)
):
    return await service.get_posts(type, limit)

@router.get("/banners", response_model=list[BannerRead])
async def read_banners(
    service: ContentService = Depends(get_content_service)
):
    return await service.get_banners()