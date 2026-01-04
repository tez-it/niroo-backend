from typing import Optional
from datetime import datetime
from enum import Enum
from sqlmodel import SQLModel, Field

class ContentType(str, Enum):
    NEWS = "news"
    ARTICLE = "article"

class Post(SQLModel, table=True):
    __tablename__ = "posts"
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    slug: str = Field(unique=True, index=True)
    content: str
    image_url: Optional[str] = None
    type: ContentType = Field(default=ContentType.NEWS)
    is_published: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class BannerPosition(str, Enum):
    HOME_MAIN = "home_main"
    SIDEBAR = "sidebar"

class Banner(SQLModel, table=True):
    __tablename__ = "banners"
    id: Optional[int] = Field(default=None, primary_key=True)
    image_url: str
    link_url: Optional[str] = None
    position: BannerPosition
    is_active: bool = Field(default=True)