"""
Retrieval models.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class SearchResult(BaseModel):
    """
    One retrieval result.
    """

    chunk_id: int

    source_document: str

    text: str

    score: float
    document_id: str | None = None
    page_number: int | None = None
    section: str | None = None
