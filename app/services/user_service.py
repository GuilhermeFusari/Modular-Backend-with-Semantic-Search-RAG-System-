from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import get_password_hash

async def create_user(db: AsyncSession, user_in: UserCreate):
    # 1. Verifica se o email já existe no banco
    # (Select * from users where email = ...)
    query = select(User).where(User.email == user_in.email)
    result = await db.execute(query)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        # Se já existe, retornamos None (a API vai tratar o erro depois)
        return None

    # 2. Cria o objeto User com a senha hasheada
    db_user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        is_active=True
    )

    # 3. Adiciona e Salva (Commit)
    db.add(db_user)
    await db.commit()
    
    # 4. Atualiza o objeto com o ID gerado pelo banco
    await db.refresh(db_user)
    
    return db_user