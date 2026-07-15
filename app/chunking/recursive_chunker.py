"""
Production recursive text chunker.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.chunking.base_chunker import BaseChunker
from app.chunking.models import Chunk
from app.core.config import settings
from app.ingestion.models import Document


class RecursiveChunker(BaseChunker):
    """
    Production-ready recursive chunker.
    """

    def __init__(self):

        self.splitter = RecursiveCharacterTextSplitter(

            chunk_size=settings.CHUNK_SIZE,

            chunk_overlap=settings.CHUNK_OVERLAP,

            separators=[
                "\n# ",
                "\n## ",
                "\n### ",
                "\n\n",
                "\n",
                ". ",
                "! ",
                "? ",
                " ",
                "",
            ],

            length_function=len,

            is_separator_regex=False,
        )

    def chunk(self, document: Document) -> list[Chunk]:

        texts = self.splitter.split_text(document.text)

        chunks = []

        current_position = 0

        for idx, text in enumerate(texts):

            start = document.text.find(text, current_position)

            if start == -1:
                start = current_position

            end = start + len(text)

            chunks.append(

                Chunk(

                    chunk_id=idx + 1,

                    text=text,

                    start_char=start,

                    end_char=end,

                    source_document=document.metadata.filename,
                )

            )

            current_position = end

        return chunks
