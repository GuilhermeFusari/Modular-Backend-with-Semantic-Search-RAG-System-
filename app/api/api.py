from fastapi import APIRouter
from app.api.v1.endpoints import users, login, documents

api_router = APIRouter()

# Inclui a rota de usuários com o prefixo "/users"
# Resultado final: /api/v1/users/
api_router.include_router(login.router, tags=["login"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])