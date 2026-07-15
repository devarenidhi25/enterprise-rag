from pathlib import Path

from app.chunking.recursive_chunker import RecursiveChunker
from app.embeddings.embedder import EmbeddingService
from app.ingestion.cleaning.text_cleaner import TextCleaner
from app.ingestion.loaders.pdf_loader import PDFLoader
from app.vectorstore.qdrant_store import QdrantStore

loader = PDFLoader()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document = loader.load(pdf)

document.text = TextCleaner.clean(document.text)

chunker = RecursiveChunker()

chunks = chunker.chunk(document)

embedder = EmbeddingService()

records = embedder.embed_chunks(chunks)

store = QdrantStore()

store.reset_collection()

store.create_collection(
    vector_size=embedder.dimension,
)

store.index_embeddings(records)
