from pathlib import Path
from docx import Document as DocxDocument
from app.ingestion.models import Document, DocumentMetadata
from app.ingestion.loaders.base_loader import BaseLoader

class DOCXLoader(BaseLoader):
    def load(self, file_path: Path) -> Document:
        doc = DocxDocument(file_path)
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return Document(text=text, metadata=DocumentMetadata(filename=file_path.name, file_type=".docx", pages=1), extra={"pages": [{"page_number": 1, "text": text}]})
