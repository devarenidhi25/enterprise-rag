"""
Application lifecycle events.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.logger import logger
from app.core.paths import create_directories


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events.
    """

    logger.info("Starting Enterprise RAG Backend...")

    create_directories()

    logger.success("Project directories verified.")

    yield

    logger.info("Shutting down Enterprise RAG Backend...")
