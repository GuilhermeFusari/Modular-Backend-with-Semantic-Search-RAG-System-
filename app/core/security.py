import bcrypt
from app.core.config import settings
from jose import jwt
from datetime import datetime, timedelta, timezone

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica se a senha crua bate com o hash do banco.
    """
    # O bcrypt pede bytes, então convertemos com .encode('utf-8')
    return bcrypt.checkpw(
        plain_password.encode('utf-8'), 
        hashed_password.encode('utf-8')
    )

def get_password_hash(password: str) -> str:
    """
    Transforma senha crua em hash seguro.
    """
    # 1. Converte senha para bytes
    pwd_bytes = password.encode('utf-8')
    # 2. Gera um 'salt' (tempero aleatório)
    salt = bcrypt.gensalt()
    # 3. Cria o hash
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    
    # 4. Retorna como string para salvar no banco de dados
    return hashed.decode('utf-8')

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """
    Cria um JWT (JSON Web Token) com tempo de expiração.
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    
    # Adiciona a data de expiração no token
    to_encode.update({"exp": expire})
    
    # Cria o token codificado usando a CHAVE SECRETA
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    return encoded_jwt