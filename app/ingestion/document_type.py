"""
Document type detection.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from enum import Enum


class DocumentType(str, Enum):
    RESUME = "resume"
    RESEARCH = "research"
    MARKDOWN = "markdown"
    GENERIC = "generic"


class DocumentTypeDetector:
    """
    Detect document type using lightweight heuristics.
    """

    RESUME_KEYWORDS = {
        "education",
        "skills",
        "technical skills",
        "projects",
        "experience",
        "certifications",
        "achievements",
    }

    RESEARCH_KEYWORDS = {
        "abstract",
        "introduction",
        "methodology",
        "results",
        "discussion",
        "conclusion",
        "references",
    }

    def detect(self, text: str) -> DocumentType:

        text = text.lower()

        if "#" in text:
            return DocumentType.MARKDOWN

        resume_matches = sum(
            keyword in text for keyword in self.RESUME_KEYWORDS
        )

        if resume_matches >= 3:
            return DocumentType.RESUME

        research_matches = sum(
            keyword in text for keyword in self.RESEARCH_KEYWORDS
        )

        if research_matches >= 3:
            return DocumentType.RESEARCH

        return DocumentType.GENERIC
