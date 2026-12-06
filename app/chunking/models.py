"""
Chunk models.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class Chunk(BaseModel):
    """
    Represents one chunk of a document.
    """

    chunk_id: int

    text: str

    start_char: int

    end_char: int

    source_document: str

    page_number: int | None = None

    section: str | None = None

    document_id: str | None = None
