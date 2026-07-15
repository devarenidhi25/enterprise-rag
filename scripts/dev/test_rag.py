from app.rag.chain import RAGChain

rag = RAGChain()

response = rag.ask(

    "What projects has Aryan built?"

)

print("=" * 80)
print("QUESTION")
print("=" * 80)
print(response.question)

print()

print("=" * 80)
print("ANSWER")
print("=" * 80)
print(response.answer)

print()

print("=" * 80)
print("RETRIEVED CHUNKS")
print("=" * 80)

for chunk in response.retrieved_chunks:

    print()

    print(f"Chunk : {chunk.chunk_id}")

    print(f"Score : {chunk.score:.3f}")

    print("-" * 60)

    print(chunk.text[:250])

    print()
