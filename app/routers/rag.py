"""
RAG query API.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from fastapi import APIRouter
from pydantic import BaseModel

from app.rag.chain import RAGChain

router = APIRouter(prefix="/rag", tags=["RAG"])

chain = RAGChain()


class QueryRequest(BaseModel):
    question: str
    top_k: int = 3


@router.post("/query")
def query_rag(request: QueryRequest):
    """
    Answer a question using the configured RAG pipeline.
    """

    return chain.ask(request.question, top_k=request.top_k)
