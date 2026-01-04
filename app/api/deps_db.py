from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_session_factory

# =================================================================
# 1. وابستگی دیتابیس (Database Dependency)
# =================================================================
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    یک سشن دیتابیس Async ایجاد می‌کند و پس از پایان ریکوئست آن را می‌بندد.
    """
    async with async_session_factory() as session:
        try:
            yield session
            # ما اینجا commit نمی‌کنیم. 
            # کنترل commit باید دستِ Router باشد تا تراکنش‌ها درست مدیریت شوند.
        except Exception:
            # اگر خطایی رخ داد، تغییرات را برگردان (Rollback)
            await session.rollback()
            raise
        finally:
            # همیشه سشن را ببند تا Connection Pool پر نشود
            await session.close()
