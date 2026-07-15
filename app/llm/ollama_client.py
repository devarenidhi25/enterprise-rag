"""
Ollama Client.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import ollama

from app.core.config import settings
from app.llm.models import LLMResponse


class OllamaClient:
    """
    Wrapper around Ollama.
    """

    def __init__(self):

        self.model = settings.LLM_MODEL

    def generate(
        self,
        prompt: str,
    ) -> LLMResponse:

        response = ollama.chat(

            model=self.model,

            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        return LLMResponse(

            model=self.model,

            response=response["message"]["content"].strip(),
        )
