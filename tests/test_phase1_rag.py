import os
import sys
from pathlib import Path
os.environ["DEBUG"] = "true"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ingestion.models import Document, DocumentMetadata
from app.chunking.recursive_chunker import RecursiveChunker
from app.retrieval.models import SearchResult
from app.generation.context_builder import ContextBuilder
from app.generation.prompt_builder import PromptBuilder


def test_chunker_preserves_page_and_heading_metadata():
    doc = Document(text="# Overview\nThis is a document.\n" * 30,
        metadata=DocumentMetadata(filename="sample.md", file_type=".md", pages=2),
        extra={"pages": [{"page_number": 2, "text": "# Overview\n" + "Useful content. " * 50}]},
        document_id="doc-123")
    chunks = RecursiveChunker().chunk(doc)
    assert chunks
    assert all(c.page_number == 2 and c.document_id == "doc-123" for c in chunks)
    assert all(c.section == "Overview" for c in chunks)


def test_context_contains_filename_page_and_section():
    context, sources = ContextBuilder().build([SearchResult(chunk_id=2, source_document="report.pdf",
        text="Finding", score=.8, page_number=4, section="Results")])
    assert "report.pdf, page 4, section Results" in context
    assert sources == [2]


def test_prompt_uses_document_summary_for_overview_and_cites_evidence():
    result = SearchResult(chunk_id=1, source_document="report.pdf", text="Revenue increased.",
        score=.9, page_number=3)
    prompt = PromptBuilder().build("What is this document about?", [result], "A report about revenue.")
    assert "Document-level summary" in prompt
    assert "report.pdf, p. 3" in prompt
    assert "If evidence is insufficient" in prompt


def test_prompt_does_not_use_summary_for_factual_query():
    prompt = PromptBuilder().build("What was revenue?", [], "A report about revenue.")
    assert "Document-level summary" not in prompt
    assert "No sufficiently relevant evidence" in prompt


if __name__ == "__main__":
    for name, value in list(globals().items()):
        if name.startswith("test_") and callable(value):
            value()
            print(f"PASS {name}")
