import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

# تنظیمات لاگر
logger = logging.getLogger(__name__)

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    مدیریت خطاهای استاندارد HTTP (مثل 404, 403, 401)
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "error_code": "HTTP_ERROR",
            "message": exc.detail,
        },
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    مدیریت خطاهای اعتبارسنجی (Pydantic)
    """
    errors = []
    for error in exc.errors():
        field = ".".join(str(x) for x in error["loc"] if x != "body")
        msg = error["msg"]
        errors.append(f"{field}: {msg}")

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status_code": 422,
            "error_code": "VALIDATION_ERROR",
            "message": "Validation failed",
            "detail": errors,
        },
    )

async def db_exception_handler(request: Request, exc: SQLAlchemyError):
    """
    مدیریت خطاهای دیتابیس
    """
    logger.error(f"Database error: {str(exc)}")
    
    # خطای یکتایی (مثلاً ایمیل تکراری)
    if isinstance(exc, IntegrityError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "status_code": 409,
                "error_code": "CONFLICT",
                "message": "Resource already exists or constraint violation.",
                # "detail": str(exc.orig) # در پروداکشن نباید جزئیات فنی را نشان داد
            },
        )
        
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status_code": 500,
            "error_code": "DATABASE_ERROR",
            "message": "Database operation failed.",
        },
    )

async def general_exception_handler(request: Request, exc: Exception):
    """
    مدیریت تمام خطاهای پیش‌بینی نشده (Internal Server Error)
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status_code": 500,
            "error_code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred. Please contact support.",
        },
    )
