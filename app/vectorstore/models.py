"""
Vector Store models.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class CollectionInfo(BaseModel):

    name: str

    vector_size: int

    distance: str
