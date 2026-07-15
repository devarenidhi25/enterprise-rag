from pathlib import Path

from app.embeddings.embedder import EmbeddingService
from app.ingestion.pipeline import IngestionPipeline

pipeline = IngestionPipeline()

embedder = EmbeddingService()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document, chunks = pipeline.ingest(pdf)

records = embedder.embed_chunks(chunks)

print("=" * 70)

print(f"Embedded Chunks : {len(records)}")

print("=" * 70)

first = records[0]

print("Chunk ID:", first.chunk_id)

print("Document:", first.source_document)

print("Dimension:", first.dimension)

print("First 10 Values:")

print(first.embedding[:10])
