from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

# Importações do projeto
from app.core.config import settings
from app.api.api import api_router  # Suas rotas (Users, etc)
from app.db.session import get_db   # Sua conexão com o banco

app = FastAPI(title=settings.PROJECT_NAME)

# 1. Liga as rotas da API (v1/users, etc.)
# Isso faz o endpoint de cadastro funcionar
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"status": "System Online", "version": "0.1.0"}

# 2. Mantém o Health Check VERDADEIRO
# Ele testa se o banco responde antes de dizer "OK"
@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        # Pergunta simples ao banco: "Você está vivo?"
        result = await db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database_connection": "OK",
            "query_result": result.scalar()
        }
    except Exception as e:
        return {
            "status": "critical",
            "database_connection": "ERROR",
            "detail": str(e)
        }