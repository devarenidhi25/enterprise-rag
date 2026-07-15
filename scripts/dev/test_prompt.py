from app.generation.context_builder import ContextBuilder
from app.generation.prompt_builder import PromptBuilder
from app.retrieval.qdrant_retriever import QdrantRetriever

retriever = QdrantRetriever()

builder = ContextBuilder()

prompt_builder = PromptBuilder()

query = "What projects has Aryan built?"

results = retriever.retrieve(query)

context, sources = builder.build(results)

prompt = prompt_builder.build(
    question=query,
    context=context,
)

print("=" * 80)
print(f"Retrieved Chunks : {len(results)}")
print(f"Context Length   : {len(context)} characters")
print("=" * 80)

print(prompt)

print("=" * 80)
print("Sources :", sources)
