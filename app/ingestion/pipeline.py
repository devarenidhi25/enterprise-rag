"""
Document ingestion pipeline.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pathlib import Path

from app.chunking.recursive_chunker import RecursiveChunker
from app.ingestion.cleaning.text_cleaner import TextCleaner
from app.ingestion.loaders.pdf_loader import PDFLoader
from app.ingestion.models import Document
from app.chunking.models import Chunk


class IngestionPipeline:
    """
    Orchestrates document ingestion.

    Pipeline:

    Load Document
            ↓
    OCR (later)
            ↓
    Clean Text
            ↓
    Chunk Document
            ↓
    Return
    """

    def __init__(self):

        self.pdf_loader = PDFLoader()

        self.chunker = RecursiveChunker()

    def ingest(self, pdf_path: Path) -> tuple[Document, list[Chunk]]:
        """
        Ingest a PDF document.

        Returns
        -------
        Document
            Cleaned document.

        list[Chunk]
            Generated chunks.
        """

        # ------------------------
        # Load
        # ------------------------

        document = self.pdf_loader.load(pdf_path)

        # ------------------------
        # OCR
        # ------------------------

        if document.metadata.is_scanned:

            # OCR comes next phase

            pass

        # ------------------------
        # Clean
        # ------------------------

        document.text = TextCleaner.clean(document.text)

        # ------------------------
        # Chunk
        # ------------------------

        chunks = self.chunker.chunk(document)

        return document, chunks
