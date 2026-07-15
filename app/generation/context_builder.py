"""
Context Builder.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from app.retrieval.models import SearchResult


class ContextBuilder:
    """
    Builds clean context for the LLM.
    """

    def __init__(
        self,
        max_context_chars: int = 3000,
        min_score: float = 0.40,
    ):
        self.max_context_chars = max_context_chars
        self.min_score = min_score

    def build(
        self,
        results: list[SearchResult],
    ) -> tuple[str, list[int]]:

        context_parts = []

        sources = []

        seen = set()

        current_size = 0

        for rank, result in enumerate(results, start=1):

            # Ignore weak matches
            if result.score < self.min_score:
                continue

            # Remove duplicates
            if result.text in seen:
                continue

            seen.add(result.text)

            block = f"""
==================================================
Result {rank}

Source Document : {result.source_document}

Chunk ID        : {result.chunk_id}

Similarity      : {result.score:.3f}

Content
--------
{result.text}
""".strip()

            if current_size + len(block) > self.max_context_chars:
                break

            context_parts.append(block)

            sources.append(result.chunk_id)

            current_size += len(block)

        context = "\n\n".join(context_parts)

        return context, sources
