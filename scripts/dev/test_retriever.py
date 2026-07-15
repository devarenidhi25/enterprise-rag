"""
Test Qdrant Retrieval.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from app.retrieval.qdrant_retriever import QdrantRetriever

retriever = QdrantRetriever()

query = "What projects has Aryan built?"

results = retriever.retrieve(
    query=query,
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

    print(result.text)
