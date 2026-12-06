from pathlib import Path
from app.ingestion.loaders.base_loader import BaseLoader
from app.ingestion.models import Document, DocumentMetadata

class TXTLoader(BaseLoader):
    def load(self, file_path: Path) -> Document:
        text = file_path.read_text(encoding="utf-8", errors="replace")
        return Document(text=text, metadata=DocumentMetadata(filename=file_path.name, file_type=file_path.suffix.lower(), pages=1), extra={"pages": [{"page_number": 1, "text": text}]})
