"""
Base document loader.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from abc import ABC, abstractmethod
from pathlib import Path

from app.ingestion.models import Document


class BaseLoader(ABC):
    """
    Abstract base class for all document loaders.
    """

    @abstractmethod
    def load(self, file_path: Path) -> Document:
        """
        Load a document and return a Document object.
        """
        raise NotImplementedError
