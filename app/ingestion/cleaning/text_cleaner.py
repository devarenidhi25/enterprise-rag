"""
Text cleaning utilities.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import re
import unicodedata


class TextCleaner:
    """
    Cleans extracted document text.
    """

    @staticmethod
    def clean(text: str) -> str:
        """
        Clean extracted text while preserving semantic meaning.
        """

        if not text:
            return ""

        # Normalize Unicode characters
        text = unicodedata.normalize("NFKC", text)

        # Convert Windows line endings
        text = text.replace("\r\n", "\n")

        # Convert old Mac line endings
        text = text.replace("\r", "\n")

        # Replace tabs with spaces
        text = text.replace("\t", " ")

        # Collapse multiple spaces
        text = re.sub(r"[ ]{2,}", " ", text)

        # Collapse excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove trailing spaces
        text = "\n".join(line.rstrip() for line in text.split("\n"))

        return text.strip()
