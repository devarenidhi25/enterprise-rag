"""
Base chunker.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from abc import ABC, abstractmethod

from app.chunking.models import Chunk
from app.ingestion.models import Document


class BaseChunker(ABC):
    """
    Base class for all chunkers.
    """

    @abstractmethod
    def chunk(self, document: Document) -> list[Chunk]:
        """
        Split a document into chunks.
        """
        raise NotImplementedError
