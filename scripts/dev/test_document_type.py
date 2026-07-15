from pathlib import Path

from app.ingestion.document_type import DocumentTypeDetector
from app.ingestion.loaders.pdf_loader import PDFLoader

loader = PDFLoader()
detector = DocumentTypeDetector()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document = loader.load(pdf)

doc_type = detector.detect(document.text)

print(f"Detected document type: {doc_type.value}")
