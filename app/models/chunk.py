from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector 
from app.models.user import Base

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    
    # Qual documento original esse pedaço pertence?
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    
    # O pedaço de texto em si (Ex: "A mitocôndria é a casa de força...")
    content = Column(Text, nullable=False)
    
    # A ordem do pedaço no texto original (Chunk 1, Chunk 2...)
    chunk_index = Column(Integer, nullable=False)
    
    # O VETOR MÁGICO! (384 dimensões para modelos MiniLM locais)
    embedding = Column(Vector(384), nullable=False)
    
    # Relacionamento reverso
    document = relationship("Document", back_populates="chunks")