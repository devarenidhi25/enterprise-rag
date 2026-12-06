"""
Upload request and response schemas.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class UploadResponse(BaseModel):
    """
    Response returned after successfully uploading a file.
    """

    filename: str
    original_filename: str
    file_size: int
    content_type: str
    message: str
    document_id: str | None = None
    indexed_chunks: int = 0
