"""
Embedding service.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from sentence_transformers import SentenceTransformer

from app.chunking.models import Chunk
from app.core.config import settings
from app.embeddings.models import EmbeddingRecord


class EmbeddingService:
    """
    Generate embeddings for document chunks.
    """

    def __init__(self):

        print(f"Loading embedding model: {settings.EMBEDDING_MODEL}")

        self.model = SentenceTransformer(
            settings.EMBEDDING_MODEL
        )

        self.dimension = self.model.get_embedding_dimension()

        print(f"Embedding dimension: {self.dimension}")

    def embed_chunk(
        self,
        chunk: Chunk,
    ) -> EmbeddingRecord:

        vector = self.model.encode(
            chunk.text,
            normalize_embeddings=True,
        )

        return EmbeddingRecord(

            chunk_id=chunk.chunk_id,

            source_document=chunk.source_document,

            text=chunk.text,

            embedding=vector.tolist(),

            dimension=self.dimension,
        )

    def embed_query(
        self,
        query: str,
    ) -> list[float]:

        vector = self.model.encode(
            query,
            normalize_embeddings=True,
        )

        return vector.tolist()

    def embed_chunks(
        self,
        chunks: list[Chunk],
    ) -> list[EmbeddingRecord]:

        texts = [chunk.text for chunk in chunks]

        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
        )

        records = []

        for chunk, vector in zip(chunks, vectors):

            records.append(

                EmbeddingRecord(

                    chunk_id=chunk.chunk_id,

                    source_document=chunk.source_document,

                    text=chunk.text,

                    embedding=vector.tolist(),

                    dimension=self.dimension,
                )

            )

        return records
