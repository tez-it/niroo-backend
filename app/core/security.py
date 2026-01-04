from datetime import datetime, timedelta
from typing import Any, Union
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings

# تنظیمات سیستم هشینگ (Bcrypt قوی‌ترین استاندارد فعلی است)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(subject: Union[str, Any], expires_delta: timedelta = None) -> str:
    """
    تولید توکن JWT برای کاربر لاگین شده.
    subject: معمولاً شناسه کاربر (ID) است.
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # اطلاعاتی که داخل توکن ذخیره می‌شود (Payload)
    # فیلد 'sub' استاندارد JWT برای Subject است.
    to_encode = {"exp": expire, "sub": str(subject)}
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    بررسی اینکه آیا پسورد وارد شده با هش ذخیره شده مطابقت دارد یا خیر.
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    تبدیل پسورد متنی به هش (برای ذخیره در دیتابیس موقع ثبت‌نام).
    """
    return pwd_context.hash(password)