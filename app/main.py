"""
Main application entry point.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.core.config import settings
from app.core.lifecycle import lifespan
from app.routers.rag import router as rag_router
from app.routers.upload import router as upload_router
from app.routers.auth import router as auth_router
from app.routers.conversations import router as conversations_router
from app.core.database import init_db


def create_app() -> FastAPI:
    init_db()
    """
    Create and configure the FastAPI application.
    """

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Production-style Enterprise RAG Backend",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(upload_router)
    app.include_router(rag_router)
    app.include_router(auth_router)
    app.include_router(conversations_router)

    return app


app = create_app()
