"""
Chunk quality filter.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import re

from app.chunking.models import Chunk


class ChunkFilter:
    """
    Remove low-value chunks before embedding.
    """

    def __init__(
        self,
        min_chars: int = 80,
    ):
        self.min_chars = min_chars

    def filter(
        self,
        chunks: list[Chunk],
    ) -> list[Chunk]:

        filtered = []

        for chunk in chunks:

            text = chunk.text.strip()

            # Too small
            if len(text) < self.min_chars:
                continue

            # Only contact info / symbols
            words = re.findall(r"\w+", text)

            if len(words) < 10:
                continue

            filtered.append(chunk)

        return filtered
