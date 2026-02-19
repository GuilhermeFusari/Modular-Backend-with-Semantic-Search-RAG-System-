"""
[Module: Document Service]
Gerencia a persistência física e lógica dos documentos.
Refatorações aplicadas:
- Implementação de sanitização e uso de UUID para o nome dos arquivos salvos.
- Isso previne ataques de Path Traversal e evita colisões de nomes de arquivos no sistema de arquivos.
- Dependência do diretório base agora consome `settings.UPLOAD_DIR`.
"""
import os
import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document import Document
from app.models.user import User

def sanitize_filename(filename: str) -> str:
    """Gera um nome seguro combinando um UUID único e a extensão original segura."""
    ext = Path(filename).suffix
    # Evita que extensões perigosas ou duplas passem
    safe_ext = ext if ext.lower() in ['.pdf', '.txt'] else '.bin'
    return f"{uuid.uuid4().hex}{safe_ext}"

async def create_document(db: AsyncSession, file: UploadFile, current_user: User):
    safe_name = sanitize_filename(file.filename)
    file_path = os.path.join(settings.UPLOAD_DIR, safe_name)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    db_document = Document(
        filename=file.filename, # Mantemos o nome original apenas no banco para exibição visual
        content_type=file.content_type,
        file_path=file_path,    # Caminho real e seguro no disco
        status="uploaded",
        owner_id=current_user.id
    )
    
    db.add(db_document)
    await db.commit()
    await db.refresh(db_document)
    
    return db_document