from pathlib import Path

from app.chunking.recursive_chunker import RecursiveChunker
from app.ingestion.cleaning.text_cleaner import TextCleaner
from app.ingestion.loaders.pdf_loader import PDFLoader

loader = PDFLoader()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document = loader.load(pdf)

document.text = TextCleaner.clean(document.text)

chunker = RecursiveChunker()

chunks = chunker.chunk(document)

print("=" * 60)

print(f"Total Chunks : {len(chunks)}")

print("=" * 60)

for chunk in chunks:

    print()

    print(f"Chunk {chunk.chunk_id}")

    print("-" * 60)

    print(chunk.text)
