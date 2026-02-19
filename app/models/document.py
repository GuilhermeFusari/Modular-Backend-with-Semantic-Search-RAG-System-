from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.user import Base 

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    
    # Metadados do arquivo
    filename = Column(String, nullable=False) # Ex: "relatorio_financeiro.pdf"
    file_path = Column(String, nullable=False) # Caminho no disco/S3
    content_type = Column(String, nullable=False) # Ex: "application/pdf"
    
    # Status do processamento (Upload -> Processing -> Done -> Error)
    status = Column(String, default="pending", index=True)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Dono do arquivo (Relacionamento com User)
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="documents")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")