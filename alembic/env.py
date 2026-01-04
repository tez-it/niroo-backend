import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context
from sqlmodel import SQLModel

# ایمپورت تنظیمات و مدل‌ها
from app.core.config import settings
# نکته مهم: ستاره (*) باعث می‌شود تمام مدل‌ها رجیستر شوند تا Alembic آنها را ببیند
from app.models import * # دسترسی به تنظیمات alembic.ini
config = context.config

# جایگزینی URL دیتابیس در تنظیمات Alembic با URL واقعی از فایل .env
# این کار باعث می‌شود Alembic به دیتابیس درست وصل شود
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# تنظیمات لاگینگ
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# متادیتای SQLModel برای شناسایی تغییرات جداول
target_metadata = SQLModel.metadata

def run_migrations_offline() -> None:
    """
    اجرای مایگریشن در حالت آفلاین (بدون اتصال مستقیم به DB).
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    """
    اجرای مایگریشن در حالت آنلاین (با اتصال Async به DB).
    """
    # تغییر اصلی اینجاست: 
    # پارامتر poolclass=pool.NullPool را حذف کردیم.
    # حالا می‌تواند پارامترهای max_overflow را قبول کند.
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        # poolclass=pool.NullPool,  <--- این خط حذف شد تا ارور رفع شود
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())