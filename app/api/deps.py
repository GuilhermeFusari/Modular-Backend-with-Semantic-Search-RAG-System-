"""
[Module: API Dependencies (Security Auth)]
Refatorações aplicadas:
- Unificação das respostas de erro de autenticação para evitar vazamento de dados de existência de utilizador.
- Utilização de `HTTP_401_UNAUTHORIZED` para problemas de token (padrão OAuth2) em vez de 403/404 misturados.
"""
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.token import TokenPayload

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/access-token"
)

# Criamos uma exceção padrão para não vazar se o erro é no token ou no facto de o utilizador não existir
credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Não foi possível validar as credenciais",
    headers={"WWW-Authenticate": "Bearer"},
)

async def get_current_user(
    token: Annotated[str, Depends(reusable_oauth2)],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> User:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        
        # Prevenção: Valida se o ID do subscritor está presente
        if token_data.sub is None:
            raise credentials_exception
            
    except (JWTError, ValidationError):
        raise credentials_exception
    
    query = select(User).where(User.id == int(token_data.sub))
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    # Se o user não existe, levantamos o mesmo erro 401 para o atacante não saber que a conta foi apagada
    if not user:
        raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Utilizador inativo")
        
    return user