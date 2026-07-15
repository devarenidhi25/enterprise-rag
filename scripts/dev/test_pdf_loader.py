from pathlib import Path

from app.ingestion.loaders.pdf_loader import PDFLoader

loader = PDFLoader()

pdf_path = Path("data/raw/pdfs")

pdf_files = list(pdf_path.glob("*.pdf"))

if not pdf_files:
    print("No PDF found in data/raw/pdfs")
    exit()

document = loader.load(pdf_files[0])

print("\n========== METADATA ==========\n")

print(document.metadata)

print("\n========== EXTRA ==========\n")

print(document.extra)

print("\n========== FIRST 1000 CHARACTERS ==========\n")

print(document.text[:1000])
