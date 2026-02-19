"""
[Module: Application Entrypoint]
Inicialização da instância FastAPI e registro de middlewares e rotas.
Refatorações aplicadas:
- Adição do middleware de CORS para garantir comunicação segura e funcional com o frontend.
- Organização das importações e injeções de dependência.
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.api.api import api_router
from app.db.session import get_db

app = FastAPI(title=settings.PROJECT_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, restrinja aos domínios corretos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"status": "System Online", "version": "0.1.0"}

@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "OK"}
    except Exception as e:
        return {"status": "critical", "database": "ERROR", "detail": str(e)}