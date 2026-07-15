"""
Prompt Builder.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from app.retrieval.models import SearchResult


class PromptBuilder:
    """
    Builds prompts for the LLM using retrieved search results.
    """

    SYSTEM_PROMPT = """
You are an Enterprise Retrieval-Augmented Generation (RAG) assistant.

You MUST answer ONLY using the provided context.

Rules:

1. Never use outside knowledge.

2. If the answer cannot be found in the context, reply exactly:

"The information is not available in the provided documents."

3. If multiple retrieved results contain useful information,
combine them into one coherent answer.

4. Do not mention chunk numbers or similarity scores.

5. Be concise, factual and well-structured.

6. Never hallucinate.
""".strip()

    def build(
        self,
        question: str,
        results: list[SearchResult],
    ) -> str:

        context = ""

        for index, result in enumerate(results, start=1):

            context += f"""
Result {index}

Source Document : {result.source_document}

Chunk ID        : {result.chunk_id}

Similarity      : {result.score:.3f}

Content
--------
{result.text}

==================================================
"""

        prompt = f"""
{self.SYSTEM_PROMPT}

==================================================

CONTEXT

==================================================

{context}

QUESTION

{question}

==================================================

ANSWER
"""

        return prompt.strip()
