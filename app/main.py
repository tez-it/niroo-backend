import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.api.v1.api import api_router
from app.api.errors import (
    http_exception_handler,
    validation_exception_handler,
    db_exception_handler,
    general_exception_handler,
)

# =================================================================
# 1. تنظیمات چرخه حیات (Lifespan Events)
# =================================================================
# در نسخه‌های جدید FastAPI، این روش استاندارد برای کارهایی است که
# باید قبل از روشن شدن یا بعد از خاموش شدن سرور انجام شوند.
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    print("🚀 System is starting up...")
    
    # ساخت پوشه آپلودها اگر وجود نداشته باشد (برای جلوگیری از خطای StaticFiles)
    os.makedirs("uploads", exist_ok=True)
    
    yield
    
    # --- Shutdown ---
    print("🛑 System is shutting down...")
    # اینجا می‌توانید کانکشن‌های Redis یا کارهای پس‌زمینه را ببندید

# =================================================================
# 2. ساخت اپلیکیشن اصلی
# =================================================================
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    exception_handlers={
        StarletteHTTPException: http_exception_handler,
        RequestValidationError: validation_exception_handler,
        SQLAlchemyError: db_exception_handler,
        Exception: general_exception_handler,
    }
)

# =================================================================
# 3. تنظیمات CORS (حیاتی برای ارتباط با Next.js)
# =================================================================
# اگر این بخش نباشد، فرانت‌اند شما خطای "CORS Policy" می‌دهد.
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"], # اجازه تمام متدها (GET, POST, PUT, DELETE, ...)
        allow_headers=["*"], # اجازه تمام هدرها (Authorization, Content-Type, ...)
    )

# =================================================================
# 4. سرو کردن فایل‌های استاتیک (عکس‌ها)
# =================================================================
# این خط باعث می‌شود عکس‌های آپلود شده در پوشه uploads در آدرس زیر در دسترس باشند:
# http://localhost:8000/static/image.jpg
app.mount("/static", StaticFiles(directory="uploads"), name="static")

# =================================================================
# 5. اتصال روترها (API Routes)
# =================================================================
# تمام اندپوینت‌هایی که در پوشه api/v1 ساختیم اینجا وصل می‌شوند
app.include_router(api_router, prefix=settings.API_V1_STR)

# =================================================================
# 6. اندپوینت تست ریشه (Root Endpoint)
# =================================================================
@app.get("/")
async def root():
    return {
        "project": settings.PROJECT_NAME,
        "status": "active",
        "docs_url": "http://localhost:8000/docs",
        "version": "v1"
    }

# برای دیباگ مستقیم با پایتون (اختیاری)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)