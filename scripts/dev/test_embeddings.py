"""
Test the embedding model.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import time

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "BAAI/bge-small-en-v1.5"

print("=" * 70)
print("Loading Embedding Model...")
print("=" * 70)

start = time.time()

model = SentenceTransformer(MODEL_NAME)

print(f"Loaded in {time.time()-start:.2f} seconds")

print("\nModel Name:", MODEL_NAME)

print("=" * 70)

sentences = [

    "I love Artificial Intelligence.",

    "I enjoy Machine Learning.",

    "I bought vegetables from the market.",

]

print("\nGenerating Embeddings...\n")

embeddings = model.encode(
    sentences,
    normalize_embeddings=True,
)

print("Number of Sentences :", len(sentences))

print("Embedding Dimension :", len(embeddings[0]))

print()

print("First 10 Values")

print(np.round(embeddings[0][:10], 4))

print()

print("=" * 70)

print("Cosine Similarity Matrix")

print("=" * 70)

similarity = cosine_similarity(
    embeddings,
    embeddings,
)

print(np.round(similarity, 3))
