"""
Manual semantic search.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from sklearn.metrics.pairwise import cosine_similarity

from app.core.dependencies import get_embedder
from app.embeddings.models import EmbeddingRecord
from app.retrieval.models import SearchResult


class SemanticSearcher:
    """
    Manual cosine similarity search.
    Used for learning and comparison with Qdrant.
    """

    def __init__(self):

        self.embedder = get_embedder()

    def search(
        self,
        query: str,
        records: list[EmbeddingRecord],
        top_k: int = 3,
    ) -> list[SearchResult]:

        query_vector = self.embedder.embed_query(query)

        vectors = [
            record.embedding
            for record in records
        ]

        similarities = cosine_similarity(
            [query_vector],
            vectors,
        )[0]

        ranked = sorted(
            zip(records, similarities),
            key=lambda x: x[1],
            reverse=True,
        )

        results = []

        for record, score in ranked[:top_k]:

            results.append(
                SearchResult(
                    chunk_id=record.chunk_id,
                    source_document=record.source_document,
                    text=record.text,
                    score=float(score),
                )
            )

        return results
