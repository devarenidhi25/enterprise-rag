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
from qdrant_client.models import Filter, FieldCondition, MatchValue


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
        source_document: str | None = None,
        document_id: str | None = None,
    ) -> list[SearchResult]:

        try:
            query_vector = self.embedder.embed_query(query)

            response = self.store.client.query_points(
                collection_name=self.store.collection_name,
                query=query_vector,
                limit=top_k,
                query_filter=(Filter(must=[FieldCondition(key="document_id", match=MatchValue(value=document_id)), FieldCondition(key="record_type", match=MatchValue(value="chunk"))]) if document_id else (Filter(must=[FieldCondition(key="document", match=MatchValue(value=source_document))]) if source_document else None)),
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
                    document_id=payload.get("document_id"),
                    page_number=payload.get("page_number"),
                    section=payload.get("section"),
                )
            )

        return retrieved
