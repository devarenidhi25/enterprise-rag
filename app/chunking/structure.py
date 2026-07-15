"""
Document structure extraction.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import re

from pydantic import BaseModel

from app.ingestion.document_type import DocumentType


class SemanticBlock(BaseModel):
    """
    One semantic section of a document.
    """

    title: str

    content: str


class StructureExtractor:
    """
    Extract semantic blocks from a document.
    """

    RESUME_HEADERS = {
        "summary",
        "education",
        "technical skills",
        "skills",
        "projects",
        "experience",
        "certifications",
        "achievements",
    }

    RESEARCH_HEADERS = {
        "abstract",
        "introduction",
        "related work",
        "methodology",
        "methods",
        "results",
        "discussion",
        "conclusion",
        "references",
    }

    def extract(
        self,
        text: str,
        document_type: DocumentType,
    ) -> list[SemanticBlock]:

        if document_type == DocumentType.RESUME:
            return self._extract_resume(text)

        if document_type == DocumentType.RESEARCH:
            return self._extract_research(text)

        return [
            SemanticBlock(
                title="Document",
                content=text,
            )
        ]

    def _extract_resume(
        self,
        text: str,
    ) -> list[SemanticBlock]:

        blocks = []

        current_title = "Header"

        current_lines = []

        for line in text.splitlines():

            stripped = line.strip()

            if not stripped:
                continue

            if stripped.lower() in self.RESUME_HEADERS:

                if current_lines:

                    blocks.append(
                        SemanticBlock(
                            title=current_title,
                            content="\n".join(current_lines),
                        )
                    )

                current_title = stripped

                current_lines = []

            else:

                current_lines.append(stripped)

        if current_lines:

            blocks.append(
                SemanticBlock(
                    title=current_title,
                    content="\n".join(current_lines),
                )
            )

        return blocks

    def _extract_research(
        self,
        text: str,
    ) -> list[SemanticBlock]:

        pattern = re.compile(
            r"^(Abstract|Introduction|Related Work|Methodology|Methods|Results|Discussion|Conclusion|References)$",
            re.IGNORECASE | re.MULTILINE,
        )

        matches = list(pattern.finditer(text))

        if not matches:
            return [
                SemanticBlock(
                    title="Document",
                    content=text,
                )
            ]

        blocks = []

        for i, match in enumerate(matches):

            start = match.end()

            end = (
                matches[i + 1].start()
                if i + 1 < len(matches)
                else len(text)
            )

            blocks.append(
                SemanticBlock(
                    title=match.group(),
                    content=text[start:end].strip(),
                )
            )

        return blocks
