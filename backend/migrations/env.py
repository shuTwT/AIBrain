import asyncio

from alembic.context import MigrationContext, config
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.core.config import get_settings
from app.models import Base

settings = get_settings()

config.set_main_option("sqlalchemy.url", settings.database_url)


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context = MigrationContext.configure(url=url)

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection):
    context = MigrationContext.configure(connection=connection)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations():
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=None,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online():
    asyncio.run(run_async_migrations())


if config.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()