"""
RAG models.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel

from app.retrieval.models import SearchResult


class RAGResponse(BaseModel):
    """
    Final response returned by the RAG pipeline.
    """

    question: str

    answer: str

    retrieved_chunks: list[SearchResult]
