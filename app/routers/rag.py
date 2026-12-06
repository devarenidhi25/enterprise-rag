"""
RAG query API.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.rag.chain import RAGChain
from app.core.auth import get_current_user

router = APIRouter(prefix="/rag", tags=["RAG"])

chain = RAGChain()


class QueryRequest(BaseModel):
    question: str
    top_k: int = 3
    document_id: str | None = None


@router.post("/query")
def query_rag(request: QueryRequest, user=Depends(get_current_user)):
    """
    Answer a question using the configured RAG pipeline.
    """

    return chain.ask(request.question, top_k=request.top_k, document_id=request.document_id)
