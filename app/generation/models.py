"""
Generation models.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class LLMResponse(BaseModel):
    """
    Response returned by the LLM.
    """

    answer: str

    sources: list[int]
