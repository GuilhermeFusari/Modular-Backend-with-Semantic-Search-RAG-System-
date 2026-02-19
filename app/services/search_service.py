from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.chunk import DocumentChunk
from app.core.rag import rag_model
from app.schemas.search import SearchResult

async def search_similar_chunks(db: AsyncSession, query: str, top_k: int = 3) -> list[SearchResult]:
    # 1. Vetoriza a pergunta do usuário
    query_vector = rag_model.get_embedding(query)

    # 2. Busca no banco usando Cosine Distance (Operador <=>)
    # A função cosine_distance ordena do MENOR (mais parecido) para o MAIOR
    stmt = (
        select(DocumentChunk)
        .order_by(DocumentChunk.embedding.cosine_distance(query_vector))
        .limit(top_k)
    )
    
    result = await db.execute(stmt)
    chunks = result.scalars().all()

    # 3. Formata a resposta
    response = []
    for chunk in chunks:
        # Nota: O pgvector não retorna o score exato no select simples,
        # mas sabemos que eles são os mais próximos pela ordenação.
        response.append(SearchResult(
            text=chunk.content,
            document_id=chunk.document_id,
            score=0.0 # Placeholder, podemos refinar depois para mostrar a distância exata
        ))
        
    return response