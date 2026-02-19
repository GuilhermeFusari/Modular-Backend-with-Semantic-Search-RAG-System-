from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 1. Cria o motor do banco
engine = create_async_engine(settings.DATABASE_URL, echo=False)

# 2. Cria a fábrica de sessões (O tal do SessionLocal)
# É essa variável que estava faltando ou com nome diferente!
SessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# 3. Função de dependência para o FastAPI (Rota)
async def get_db():
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()