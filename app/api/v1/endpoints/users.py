from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import create_user
from app.api import deps
from app.models.user import User

router = APIRouter()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Cria um novo usuário no sistema.
    """
    # Chama o serviço que criamos no passo anterior
    user = await create_user(db, user_in)
    
    if not user:
        # Se o serviço retornou None, é porque o email já existe
        raise HTTPException(
            status_code=400,
            detail="O email já está cadastrado no sistema."
        )
    
    return user

@router.get("/me", response_model=UserResponse)
async def read_user_me(
    current_user: User = Depends(deps.get_current_user)
):
    """
    Retorna os dados do usuário logado (requer Token).
    """
    return current_user