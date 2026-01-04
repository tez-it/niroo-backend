# استفاده از پایتون سبک
FROM python:3.11-slim

# تنظیم متغیرهای محیطی برای جلوگیری از تولید فایل‌های اضافی پایتون
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# نصب وابستگی‌های سیستم (برای کامپایل برخی پکیج‌ها)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# کپی و نصب نیازمندی‌ها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# کپی کل پروژه
COPY . .

# پورت پیش‌فرض FastAPI
EXPOSE 8000

# دستور اجرا (همراه با اجرای مایگریشن‌ها قبل از استارت)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port 8000"]