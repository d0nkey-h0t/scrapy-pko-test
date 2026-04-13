import os
import sys
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context
from dotenv import load_dotenv

load_dotenv()

# Загрузка конфига
config = context.config

# Настройка логирования (опционально)
if config.config_file_name:
    fileConfig(config.config_file_name)

# Определение DATABASE_URL
db_url = os.getenv('DATABASE_URL') or config.get_main_option('sqlalchemy.url')
if not db_url:
    raise RuntimeError("DATABASE_URL not set in environment and not defined in alembic.ini")

# Обновляем конфиг (для offline-режима)
config.set_main_option('sqlalchemy.url', db_url)

# Добавляем корень проекта в путь
project_root = os.path.abspath(os.path.join(str(os.path.dirname(__file__)), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
# Импорт метаданных
from fedresurs_scraper.models import Base
target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online():
    # Используем DATABASE_URL напрямую для асинхронного подключения
    connectable = create_async_engine(
        db_url,
        poolclass=pool.NullPool,
    )
    # connectable = AsyncEngine(
    #     engine_from_config(
    #         config.get_section(name=config.config_ini_section),
    #         prefix="sqlalchemy.",
    #         poolclass=pool.NullPool,
    #         future=True,
    #     )
    # )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
