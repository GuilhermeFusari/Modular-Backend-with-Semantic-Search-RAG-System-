from pydantic import BaseModel
from typing import List

class SearchRequest(BaseModel):
    query: str
    top_k: int = 3  # Quantos trechos retornar (padrão 3)

class SearchResult(BaseModel):
    text: str
    document_id: int
    score: float  # Distância (quanto menor, mais parecido)