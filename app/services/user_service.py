"""
[Module: User Service]
Lida com a lógica de negócio dos utilizadores.
Refatorações aplicadas:
- O Anti-Pattern de retornar 'None' para casos de erro foi removido.
- O serviço agora é responsável por ditar a regra de negócio (Emails não podem duplicar) e levanta uma exceção clara.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import get_password_hash

class UserAlreadyExistsError(Exception):
    """Exceção de domínio para conflito de utilizadores."""
    pass

async def create_user(db: AsyncSession, user_in: UserCreate) -> User:
    query = select(User).where(User.email == user_in.email)
    result = await db.execute(query)
    
    if result.scalar_one_or_none():
        raise UserAlreadyExistsError(f"O email {user_in.email} já está em uso.")

    db_user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        is_active=True
    )

    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    return db_user