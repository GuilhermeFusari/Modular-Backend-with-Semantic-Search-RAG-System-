"""
[Module: Users API Router]
Refatorações aplicadas:
- O Controller agora apenas mapeia Exceções de Domínio (Business Logic) para Códigos HTTP corretos (HTTP 409 Conflict).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import create_user, UserAlreadyExistsError

router = APIRouter()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    try:
        user = await create_user(db, user_in)
        return user
    except UserAlreadyExistsError as e:
        # Mapeia erro de negócio para HTTP 409 (Conflito) em vez de 400 genérico
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )