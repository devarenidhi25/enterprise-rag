"""
Document models used throughout the ingestion pipeline.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from typing import Any

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    """
    Metadata extracted from a document.
    """

    filename: str

    file_type: str

    pages: int

    title: str | None = None

    author: str | None = None

    producer: str | None = None

    creator: str | None = None

    creation_date: str | None = None

    modification_date: str | None = None

    is_scanned: bool = False


class Document(BaseModel):
    """
    Standard document object returned by every loader.
    """

    text: str

    metadata: DocumentMetadata

    extra: dict[str, Any] = Field(default_factory=dict)

    document_id: str | None = None
