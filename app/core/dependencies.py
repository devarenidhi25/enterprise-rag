"""
Application dependencies.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from functools import lru_cache

from app.embeddings.embedder import EmbeddingService
from app.vectorstore.qdrant_store import QdrantStore


@lru_cache(maxsize=1)
def get_embedder() -> EmbeddingService:
    """
    Singleton Embedding Service.
    """
    return EmbeddingService()


@lru_cache(maxsize=1)
def get_qdrant_store() -> QdrantStore:
    """
    Singleton Qdrant Store.
    """
    return QdrantStore()
