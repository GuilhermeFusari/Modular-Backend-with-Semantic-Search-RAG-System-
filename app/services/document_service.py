import os
import shutil
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document
from app.models.user import User

# Onde vamos salvar os arquivos dentro do Docker
UPLOAD_DIR = "uploads"

async def create_document(db: AsyncSession, file: UploadFile, current_user: User):
    # 1. Cria a pasta se não existir
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # 2. Define o caminho final (ex: uploads/relatorio.pdf)
    # Nota: Em produção, usaríamos UUID para evitar nomes duplicados
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # 3. Grava o arquivo no disco (físico)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # 4. Grava os metadados no Banco
    db_document = Document(
        filename=file.filename,
        content_type=file.content_type,
        file_path=file_path,
        status="uploaded", # Status inicial
        owner_id=current_user.id
    )
    
    db.add(db_document)
    await db.commit()
    await db.refresh(db_document)
    
    return db_document