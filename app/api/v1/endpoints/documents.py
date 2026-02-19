"""
[Module: Documents API Router]
Lida com rotas de upload, listagem, busca e chat (RAG) para documentos.
Refatorações aplicadas:
- Delegação de erros do LLM para levantar um erro HTTP 503 quando indisponível.
"""
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.services.processing_service import process_document_pipeline
from app.db.session import get_db
from app.api import deps
from app.models.user import User
from pydantic import BaseModel
from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.services.document_service import create_document
from app.schemas.search import SearchRequest, SearchResult
from app.services.search_service import search_similar_chunks
from app.services.llm_service import generate_answer

router = APIRouter()

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    
@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    if file.content_type not in ["application/pdf", "text/plain"]:
        raise HTTPException(400, detail="Apenas PDF ou TXT são permitidos por enquanto.")

    new_doc = await create_document(db, file, current_user)
    background_tasks.add_task(process_document_pipeline, new_doc.id)
    return new_doc

@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    query = select(Document).where(Document.owner_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all()

@router.post("/search", response_model=List[SearchResult])
async def search_documents(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    results = await search_similar_chunks(db, request.query, request.top_k)
    return results


"""
[Endpoint Refactoring Notes]
O tratamento de exceções do serviço LLM agora é devidamente propagado para um HTTPException,
mantendo os status codes do REST consistentes em caso de indisponibilidade da IA.
"""
@router.post("/chat", response_model=ChatResponse)
async def chat_with_document(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    search_results = await search_similar_chunks(db, request.query, top_k=3)
    
    if not search_results:
        return ChatResponse(
            answer="Não encontrei informações relevantes nos seus documentos para responder isso.",
            sources=[]
        )

    context_texts = [res.text for res in search_results]

    try:
        ai_answer = generate_answer(request.query, context_texts)
    except RuntimeError as e:
        # Se a IA estiver fora do ar, avisa o frontend com status 503 (Serviço Indisponível)
        raise HTTPException(status_code=503, detail=str(e))

    return ChatResponse(answer=ai_answer, sources=context_texts)