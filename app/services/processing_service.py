import pypdf
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document
from app.models.chunk import DocumentChunk
from app.core.rag import rag_model
from app.db.session import SessionLocal

# Configuração do Chunking Manual
CHUNK_SIZE = 500  # Caracteres por pedaço
OVERLAP = 50      # Sobreposição (para não perder contexto entre cortes)

def extract_text_from_pdf(file_path: str) -> str:
    """Lê um PDF e retorna todo o texto cru."""
    text = ""
    try:
        reader = pypdf.PdfReader(file_path)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    except Exception as e:
        print(f"❌ Erro ao ler PDF: {e}")
    return text

def manual_chunking(text: str, size: int, overlap: int) -> list[str]:
    """
    Corta o texto usando a técnica 'Sliding Window' (Janela Deslizante).
    Ex: [0-500], [450-950], [900-1400]...
    """
    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = start + size
        chunk = text[start:end]
        
        # Só adiciona se o chunk tiver conteúdo relevante
        if len(chunk.strip()) > 10:
            chunks.append(chunk)
        
        # Avança a janela, mas recua o overlap
        start += size - overlap
        
    return chunks

async def process_document_pipeline(document_id: int):
    print(f"🔄 Iniciando processamento do Documento ID {document_id}...")
    
    # A tarefa cria sua própria sessão de banco que não expira
    async with SessionLocal() as db:
        try:
            # 1. Busca o documento
            doc = await db.get(Document, document_id)
            if not doc:
                print("❌ Documento não encontrado.")
                return

            doc.status = "processing"
            await db.commit()

            # 2. Extração e Chunking (Lógica igual a antes)
            full_text = extract_text_from_pdf(doc.file_path)
            text_chunks = manual_chunking(full_text, 500, 50) # Tamanho 500, Overlap 50

            print(f"🧠 Vetorizando {len(text_chunks)} chunks...")

            # 3. Loop de Inserção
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
            print(f"✅ Sucesso! Documento {document_id} totalmente vetorizado.")

        except Exception as e:
            print(f"❌ Erro fatal na task: {e}")
            # Tenta salvar o erro no documento se possível
            try:
                doc.status = "failed"
                doc.error_message = str(e)
                await db.commit()
            except:
                pass