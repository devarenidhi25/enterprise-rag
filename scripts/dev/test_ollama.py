from app.llm.ollama_client import OllamaClient

client = OllamaClient()

response = client.generate(
    "Say hello in one sentence."
)

print("=" * 70)
print("MODEL")
print("=" * 70)
print(response.model)

print()

print("=" * 70)
print("RESPONSE")
print("=" * 70)
print(response.response)
