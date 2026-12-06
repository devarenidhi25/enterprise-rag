from pathlib import Path
from bs4 import BeautifulSoup
from app.ingestion.models import Document, DocumentMetadata
from app.ingestion.loaders.base_loader import BaseLoader

class HTMLLoader(BaseLoader):
    def load(self, file_path: Path) -> Document:
        text = BeautifulSoup(file_path.read_text(encoding="utf-8", errors="replace"), "html.parser").get_text("\n", strip=True)
        return Document(text=text, metadata=DocumentMetadata(filename=file_path.name, file_type=file_path.suffix.lower(), pages=1), extra={"pages": [{"page_number": 1, "text": text}]})
