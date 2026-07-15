"""
Common API response schemas.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """
    Response model for health check endpoint.
    """

    status: str
    application: str
    version: str
