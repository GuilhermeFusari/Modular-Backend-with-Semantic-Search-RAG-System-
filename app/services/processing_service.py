"""
[Module: Background Processing Service]
Responsável por extrair texto e gerar embeddings de forma assíncrona.
Refatorações aplicadas:
- Falhas na extração de texto agora levantam exceções explícitas (Fail-Fast).
- O bloco try/except principal garante que transações de banco sejam feitas corretamente via `db.rollback()` em caso de erro.
- A atualização de status para 'failed' usa uma nova transação limpa para evitar problemas de sessão corrompida.
"""
import pypdf
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document
from app.models.chunk import DocumentChunk
from app.core.rag import rag_model
from app.db.session import SessionLocal

def extract_text_from_pdf(file_path: str) -> str:
    """Extrai texto e levanta erro se o ficheiro estiver corrompido ou ilegível."""
    text = ""
    try:
        reader = pypdf.PdfReader(file_path)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except Exception as e:
        # Não podemos engolir a exceção aqui, precisamos avisar a pipeline
        raise ValueError(f"Falha ao ler o ficheiro PDF: {str(e)}")
    
    if not text.strip():
        raise ValueError("O documento PDF está vazio ou não contém texto extraível (pode ser uma imagem escaneada).")
        
    return text

def manual_chunking(text: str, size: int, overlap: int) -> list[str]:
    # ... (Mantenha o seu código original de chunking aqui) ...
    pass

async def process_document_pipeline(document_id: int):
    async with SessionLocal() as db:
        try:
            doc = await db.get(Document, document_id)
            if not doc:
                return

            doc.status = "processing"
            await db.commit()

            full_text = extract_text_from_pdf(doc.file_path)
            text_chunks = manual_chunking(full_text, 500, 50)

            for index, text_content in enumerate(text_chunks):
                vector = rag_model.get_embedding(text_content)
                db_chunk = DocumentChunk(
                    document_id=doc.id,
                    content=text_content,
                    chunk_index=index,
                    embedding=vector
                )
                db.add(db_chunk)

            doc.status = "completed"
            await db.commit()

        except Exception as e:
            # Em caso de falha de banco ou de leitura, revertemos qualquer transação pela metade
            await db.rollback()
            
            # Recarregamos o documento numa transação limpa para atualizar o erro
            doc_to_fail = await db.get(Document, document_id)
            if doc_to_fail:
                doc_to_fail.status = "failed"
                doc_to_fail.error_message = str(e)
                await db.commit()