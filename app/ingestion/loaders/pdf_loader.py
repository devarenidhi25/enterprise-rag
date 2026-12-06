"""
PDF document loader.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pathlib import Path

import fitz

from app.ingestion.loaders.base_loader import BaseLoader
from app.ingestion.models import Document, DocumentMetadata


class PDFLoader(BaseLoader):
    """
    Extract text and metadata from PDF files.
    """

    def load(self, file_path: Path) -> Document:

        pdf = fitz.open(file_path)

        page_texts = []

        empty_pages = 0

        for page in pdf:

            page_text = page.get_text()

            page_texts.append(page_text)

            if not page_text.strip():
                empty_pages += 1

        text = "\n".join(page_texts)
        page_records = [{"page_number": index + 1, "text": page_text} for index, page_text in enumerate(page_texts)]

        metadata = pdf.metadata

        document_metadata = DocumentMetadata(
            filename=file_path.name,
            file_type=".pdf",
            pages=len(pdf),
            title=metadata.get("title"),
            author=metadata.get("author"),
            producer=metadata.get("producer"),
            creator=metadata.get("creator"),
            creation_date=metadata.get("creationDate"),
            modification_date=metadata.get("modDate"),
            is_scanned=empty_pages == len(pdf),
        )

        pdf.close()

        return Document(
            text=text,
            metadata=document_metadata,
            extra={
                "empty_pages": empty_pages,
                "page_texts": page_texts,
                "pages": page_records,
            }
        )
