from pathlib import Path

from app.embeddings.embedder import EmbeddingService
from app.ingestion.pipeline import IngestionPipeline
from app.retrieval.search import SemanticSearcher

pipeline = IngestionPipeline()

embedder = EmbeddingService()

searcher = SemanticSearcher()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

_, chunks = pipeline.ingest(pdf)

records = embedder.embed_chunks(chunks)

query = "What projects has Aryan built?"

results = searcher.search(

    query=query,

    records=records,

    top_k=3,

)

print("=" * 80)

print("QUERY")

print(query)

print("=" * 80)

for i, result in enumerate(results, start=1):

    print()

    print(f"Rank {i}")

    print(f"Score : {result.score:.3f}")

    print(f"Chunk : {result.chunk_id}")

    print("-" * 80)

    print(result.text[:350])
