from pathlib import Path

from app.chunking.fixed_chunker import FixedChunker
from app.ingestion.cleaning.text_cleaner import TextCleaner
from app.ingestion.loaders.pdf_loader import PDFLoader

loader = PDFLoader()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document = loader.load(pdf)

document.text = TextCleaner.clean(document.text)

chunker = FixedChunker()

chunks = chunker.chunk(document)

print("=" * 60)
print(f"Total Chunks : {len(chunks)}")
print("=" * 60)

for chunk in chunks:
    print(f"\nChunk {chunk.chunk_id}")
    print(f"Characters : {chunk.start_char} -> {chunk.end_char}")
    print("-" * 50)
    print(chunk.text[:250])
