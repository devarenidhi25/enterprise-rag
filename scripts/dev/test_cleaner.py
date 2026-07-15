from pathlib import Path

from app.ingestion.cleaning.text_cleaner import TextCleaner
from app.ingestion.loaders.pdf_loader import PDFLoader

loader = PDFLoader()

pdf = list(Path("data/raw/pdfs").glob("*.pdf"))[0]

document = loader.load(pdf)

cleaned = TextCleaner.clean(document.text)

print("\n========== BEFORE ==========\n")

print(document.text[:800])

print("\n========== AFTER ==========\n")

print(cleaned[:800])
