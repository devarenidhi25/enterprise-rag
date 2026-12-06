from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.chunking.base_chunker import BaseChunker
from app.chunking.models import Chunk
from app.core.config import settings
from app.ingestion.models import Document

class RecursiveChunker(BaseChunker):
    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n# ", "\n## ", "\n### ", "\n\n", "\n", ". ", "! ", "? ", " ", ""])

    def chunk(self, document: Document) -> list[Chunk]:
        chunks = []
        pages = document.extra.get("pages") or [{"page_number": None, "text": document.text}]
        chunk_id = 1
        for page in pages:
            page_text = page.get("text", "")
            headings = []
            for match in __import__("re").finditer(r"(?m)^\s*(?:#{1,6}\s+(.+)|([A-Z][^\n]{2,70}):?)\s*$", page_text):
                label = match.group(1) or match.group(2)
                if label:
                    headings.append((match.start(), label.strip("# :")))
            for piece in self.splitter.split_text(page_text):
                start = page_text.find(piece)
                preceding = [h for pos, h in headings if pos <= max(0, start)]
                chunks.append(Chunk(chunk_id=chunk_id, text=piece, start_char=max(0,start),
                    end_char=max(0,start)+len(piece), source_document=document.metadata.filename,
                    page_number=page.get("page_number"), section=preceding[-1] if preceding else None,
                    document_id=document.document_id))
                chunk_id += 1
        return chunks
