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
from pathlib import Path
import json
from app.core.paths import PROCESSED_DIR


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
        document_id: str | None = None,
        conversation_history: list[dict[str, str]] | None = None,
    ) -> RAGResponse:

        try:
            retrieved = self.retriever.retrieve(
                query=question,
                top_k=top_k,
                document_id=document_id,
            )
        except QdrantConnectionError as exc:
            return RAGResponse(
                question=question,
                answer=str(exc),
                retrieved_chunks=[],
            )

        summary = None
        if document_id:
            manifest = PROCESSED_DIR / f"{document_id}.json"
            if manifest.exists():
                summary = json.loads(manifest.read_text(encoding="utf-8")).get("summary")
        # Overview summaries are whole-document evidence. Avoid a redundant embedding/Qdrant
        # lookup for these broad requests; factual questions still use scoped retrieval.
        q = question.lower().strip()
        overview = any(p in q for p in ("overview", "summarize", "summary", "what is this document about", "what's this document about", "describe this document", "main points"))
        if summary and overview:
            retrieved = []
        prompt = self.prompt_builder.build(
            question=question,
            results=retrieved,
            summary=summary,
            conversation_history=conversation_history or [],
        )

        llm_response = self.llm.generate(prompt)

        return RAGResponse(

            question=question,

            answer=llm_response.response,

            retrieved_chunks=retrieved,
        )
