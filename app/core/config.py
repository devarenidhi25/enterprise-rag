from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables.
    """

    # ----------------------------
    # Application
    # ----------------------------
    APP_NAME: str = "Enterprise RAG Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # ----------------------------
    # Server
    # ----------------------------
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # ----------------------------
    # Embedding Model
    # ----------------------------
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"

    # ----------------------------
    # Vector Database
    # ----------------------------
    VECTOR_DB: str = "qdrant"
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333

    # ----------------------------
    # LLM
    # ----------------------------
    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "qwen3:8b"

    # ----------------------------
    # OCR
    # ----------------------------
    OCR_LANGUAGE: str = "eng"

    # ----------------------------
    # Chunking
    # ----------------------------
    CHUNK_SIZE: int = 400

    CHUNK_OVERLAP: int = 80

    # ----------------------------
    # Data Directories
    # ----------------------------
    DATA_DIR: str = "data"
    RAW_DATA_DIR: str = "data/raw"
    CLEANED_DATA_DIR: str = "data/cleaned"
    CHUNKS_DIR: str = "data/chunks"
    EMBEDDINGS_DIR: str = "data/embeddings"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.

    lru_cache ensures the configuration is loaded
    only once during the application's lifetime.
    """
    return Settings()


settings = get_settings()
