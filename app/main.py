"""
Main application entry point.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from fastapi import FastAPI

from app.api.health import router as health_router
from app.core.config import settings
from app.core.lifecycle import lifespan
from app.routers.rag import router as rag_router
from app.routers.upload import router as upload_router


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    """

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Production-style Enterprise RAG Backend",
        lifespan=lifespan,
    )

    app.include_router(health_router)
    app.include_router(upload_router)
    app.include_router(rag_router)

    return app


app = create_app()
