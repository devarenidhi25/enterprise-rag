"""
Qdrant Retriever.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from app.core.dependencies import (
    get_embedder,
    get_qdrant_store,
)
from app.retrieval.models import SearchResult
from app.vectorstore.client import QdrantConnectionError


class QdrantRetriever:
    """
    Semantic Retriever using Qdrant.
    """

    def __init__(self):

        self.embedder = get_embedder()

        self.store = get_qdrant_store()

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
    ) -> list[SearchResult]:

        try:
            query_vector = self.embedder.embed_query(query)

            response = self.store.client.query_points(
                collection_name=self.store.collection_name,
                query=query_vector,
                limit=top_k,
            )
        except Exception as exc:  # pragma: no cover - defensive path
            raise QdrantConnectionError(
                "Qdrant is not reachable. Start the local Qdrant service on port 6333."
            ) from exc

        retrieved = []

        for point in response.points:

            payload = point.payload

            retrieved.append(
                SearchResult(
                    chunk_id=payload["chunk_id"],
                    source_document=payload["document"],
                    text=payload["text"],
                    score=float(point.score),
                )
            )

        return retrieved
