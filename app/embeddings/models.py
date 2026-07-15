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
