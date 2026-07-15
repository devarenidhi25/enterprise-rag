"""
Qdrant client.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from qdrant_client import QdrantClient

from app.core.config import settings


class QdrantConnectionError(RuntimeError):
    """Raised when Qdrant is unavailable."""



class QdrantConnection:
    """
    Creates a reusable Qdrant client.
    """

    def __init__(self):

        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            timeout=3,
        )

    def get_client(self) -> QdrantClient:
        return self.client
