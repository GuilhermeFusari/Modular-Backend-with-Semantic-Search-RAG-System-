import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# --- IMPORTAÇÕES PERSONALIZADAS ---
# 1. Importa as configurações (para pegar a URL do banco)
from app.core.config import settings
# 2. Importa seus modelos (para o Alembic "ver" a tabela User)
from app.models.user import Base 
# ----------------------------------

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Aponta para os metadados do seu modelo (User)
target_metadata = Base.metadata

# Sobrescreve a URL do alembic.ini com a URL real do Docker/Env
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    # Cria o engine usando a configuração Async
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online_sync():
    """Wrapper para rodar o loop assíncrono"""
    asyncio.run(run_migrations_online())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online_sync()