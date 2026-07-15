from pathlib import Path

from app.ingestion.pipeline import IngestionPipeline

pipeline = IngestionPipeline()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document, chunks = pipeline.ingest(pdf)

print("=" * 60)

print(document.metadata)

print("=" * 60)

print(f"Total Chunks : {len(chunks)}")

print("=" * 60)

for chunk in chunks:

    print()

    print(f"Chunk {chunk.chunk_id}")

    print(chunk.text[:120])

    print("-" * 60)
