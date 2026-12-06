"""
Embedding models.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class EmbeddingRecord(BaseModel):
    """
    Represents one embedded chunk.
    """

    chunk_id: int

    source_document: str

    text: str

    embedding: list[float]

    dimension: int

    document_id: str | None = None
    page_number: int | None = None
    section: str | None = None
    record_type: str = "chunk"
