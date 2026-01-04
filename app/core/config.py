from typing import List
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, computed_field

class Settings(BaseSettings):
    # --- اطلاعات کلی پروژه ---
    PROJECT_NAME: str = "Digitransfo Backend"
    API_V1_STR: str = "/api/v1"
    
    # --- تنظیمات امنیتی (حیاتی) ---
    # این کلید باید در فایل .env باشد و نباید دیفالت داشته باشد (برای امنیت)
    SECRET_KEY: str 
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 روز اعتبار توکن

    # --- تنظیمات دیتابیس (PostgreSQL) ---
    POSTGRES_SERVER: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_PORT: int = 5432

    # --- ساخت هوشمند URL دیتابیس ---
    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """
        آدرس اتصال برای درایور asyncpg
        فرمت: postgresql+asyncpg://user:pass@host:port/dbname
        """
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # --- تنظیمات CORS (دسترسی دامنه‌ها) ---
    # لیست دامنه‌های مجاز که می‌توانند به API وصل شوند (مثل فرانت‌اند Next.js)
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = [
        "http://localhost:3000",
        "http://localhost:8000",
    ]

    class Config:
        # نام فایل محیطی که باید خوانده شود
        env_file = ".env"
        case_sensitive = True

# یک نمونه گلوبال که در کل برنامه استفاده می‌شود
settings = Settings()