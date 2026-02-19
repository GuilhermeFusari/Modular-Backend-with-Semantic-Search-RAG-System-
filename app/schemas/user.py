from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional

# Base: O que é comum a todos
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool = True

# Create: O que eu preciso para criar (recebo senha crua)
class UserCreate(UserBase):
    password: str

# Response: O que eu devolvo para o frontend (SEM SENHA!)
class UserResponse(UserBase):
    id: int
    created_at: datetime

    # Configuração necessária para o Pydantic ler dados do SQLAlchemy
    model_config = ConfigDict(from_attributes=True)