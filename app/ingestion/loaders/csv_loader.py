from pathlib import Path
import csv
from app.ingestion.models import Document, DocumentMetadata
from app.ingestion.loaders.base_loader import BaseLoader

class CSVLoader(BaseLoader):
    def load(self, file_path: Path) -> Document:
        with file_path.open(encoding="utf-8-sig", newline="", errors="replace") as handle:
            text = "\n".join(" | ".join(row) for row in csv.reader(handle))
        return Document(text=text, metadata=DocumentMetadata(filename=file_path.name, file_type=".csv", pages=1), extra={"pages": [{"page_number": 1, "text": text}]})
