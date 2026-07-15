"""
RAG Chain.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from app.llm.ollama_client import OllamaClient
from app.generation.prompt_builder import PromptBuilder
from app.rag.models import RAGResponse
from app.retrieval.qdrant_retriever import QdrantRetriever
from app.vectorstore.client import QdrantConnectionError


class RAGChain:
    """
    Complete Retrieval-Augmented Generation pipeline.
    """

    def __init__(self):

        self.retriever = QdrantRetriever()

        self.prompt_builder = PromptBuilder()

        self.llm = OllamaClient()

    def ask(
        self,
        question: str,
        top_k: int = 3,
    ) -> RAGResponse:

        try:
            retrieved = self.retriever.retrieve(
                query=question,
                top_k=top_k,
            )
        except QdrantConnectionError as exc:
            return RAGResponse(
                question=question,
                answer=str(exc),
                retrieved_chunks=[],
            )

        prompt = self.prompt_builder.build(
            question=question,
            results=retrieved,
        )

        llm_response = self.llm.generate(prompt)

        return RAGResponse(

            question=question,

            answer=llm_response.response,

            retrieved_chunks=retrieved,
        )
