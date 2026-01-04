from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings

# =================================================================
# 1. ساخت موتور دیتابیس (Async Engine)
# =================================================================
# این آبجکت مسئول مدیریت ارتباطات با دیتابیس است.
engine = create_async_engine(
    settings.DATABASE_URL,
    
    # تنظیمات لاگ (در پروداکشن خاموش باشد بهتر است)
    echo=False, 
    
    # فعال‌سازی قابلیت‌های مدرن SQLAlchemy 2.0
    future=True, 
    
    # --- تنظیمات حیاتی برای High Performance (Pooling) ---
    # تعداد کانکشن‌هایی که همیشه باز می‌مانند (آماده به کار)
    pool_size=20, 
    
    # اگر ترافیک بالا رفت، تا ۱۰ کانکشن اضافه هم موقتا بساز
    max_overflow=10,
    
    # اگر کانکشن خراب شد، هر ۳۶۰۰ ثانیه (۱ ساعت) بازیافت کن
    pool_recycle=3600,
    
    # زمان انتظار برای خالی شدن یک کانکشن قبل از تایم‌اوت (ثانیه)
    pool_timeout=30 
)

# =================================================================
# 2. کارخانه ساخت سشن (Session Factory)
# =================================================================
# هر بار که در کد می‌گوییم get_db، این کارخانه یک سشن جدید می‌دهد.
async_session_factory = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    
    # نکته بسیار مهم برای Async:
    # جلوگیری از expire شدن آبجکت‌ها بعد از commit.
    # اگر True باشد، بعد از await session.commit()، دسترسی به آبجکت ارور می‌دهد.
    expire_on_commit=False,
    
    autoflush=False
)