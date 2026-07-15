from pathlib import Path

from app.chunking.structure import StructureExtractor
from app.ingestion.document_type import DocumentTypeDetector
from app.ingestion.loaders.pdf_loader import PDFLoader

loader = PDFLoader()

detector = DocumentTypeDetector()

extractor = StructureExtractor()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document = loader.load(pdf)

doc_type = detector.detect(document.text)

blocks = extractor.extract(
    document.text,
    doc_type,
)

print("=" * 60)

print(f"Document Type : {doc_type.value}")

print(f"Semantic Blocks : {len(blocks)}")

print("=" * 60)

for block in blocks:

    print()

    print(block.title)

    print("-" * 40)

    print(block.content[:250])
