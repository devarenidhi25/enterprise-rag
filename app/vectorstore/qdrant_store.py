"""
Qdrant vector store.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import hashlib

from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
)

from app.embeddings.models import EmbeddingRecord
from app.vectorstore.client import QdrantConnection


class QdrantStore:
    """
    Handles all Qdrant operations.
    """

    def __init__(
        self,
        collection_name: str = "enterprise_documents",
    ):

        self.collection_name = collection_name

        self.client = QdrantConnection().get_client()

    def create_collection(
        self,
        vector_size: int,
    ):

        collections = self.client.get_collections().collections

        existing = [
            collection.name
            for collection in collections
        ]

        if self.collection_name in existing:

            print("Collection already exists.")

            return

        self.client.create_collection(

            collection_name=self.collection_name,

            vectors_config=VectorParams(

                size=vector_size,

                distance=Distance.COSINE,

            ),

        )

        print("Collection created.")

    def reset_collection(self):

        collections = self.client.get_collections().collections

        existing = [
            collection.name
            for collection in collections
        ]

        if self.collection_name in existing:

            self.client.delete_collection(

                collection_name=self.collection_name,

            )

            print("Collection deleted.")

        print("Creating fresh collection...")

    def index_embeddings(
        self,
        records: list[EmbeddingRecord],
    ):

        points = []

        for record in records:

            point_id = hashlib.md5(

                f"{record.source_document}_{record.chunk_id}".encode()

            ).hexdigest()

            points.append(

                PointStruct(

                    id=point_id,

                    vector=record.embedding,

                    payload={

                        "document": record.source_document,

                        "chunk_id": record.chunk_id,

                        "text": record.text,

                        "dimension": record.dimension,

                    },

                )

            )

        self.client.upsert(

            collection_name=self.collection_name,

            points=points,

        )

        print(f"Indexed {len(points)} vectors.")
