from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.content import ContentType, BannerPosition

# --- Posts ---
class PostBase(BaseModel):
    title: str
    slug: str
    summary: Optional[str] = None
    image_url: Optional[str] = None
    type: ContentType = ContentType.NEWS

class PostCreate(PostBase):
    content: str # متن کامل
    is_published: bool = True

class PostRead(PostBase):
    id: int
    view_count: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class PostDetailRead(PostRead):
    content: str

# --- Banners ---
class BannerCreate(BaseModel):
    title: Optional[str] = None
    image_url: str
    link_url: Optional[str] = None
    position: BannerPosition
    is_active: bool = True

class BannerRead(BannerCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)