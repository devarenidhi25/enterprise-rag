"""
Command-line ingestion script for the enterprise RAG project.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.paths import create_directories
from app.ingestion.pipeline import IngestionPipeline


def main() -> None:
    create_directories()

    pipeline = IngestionPipeline()
    pdf_dir = Path("data/raw/pdfs")
    pdf_files = sorted(pdf_dir.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in data/raw/pdfs")
        return

    pdf_path = pdf_files[0]
    document, chunks = pipeline.ingest(pdf_path)

    print(f"Loaded: {document.metadata.filename}")
    print(f"Pages: {document.metadata.pages}")
    print(f"Chunks: {len(chunks)}")


if __name__ == "__main__":
    main()
