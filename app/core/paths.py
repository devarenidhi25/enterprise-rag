from pathlib import Path

# -------------------------------------------------------------------
# Project Root
# -------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# -------------------------------------------------------------------
# Data Directories
# -------------------------------------------------------------------

DATA_DIR = PROJECT_ROOT / "data"

RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned"
CHUNKS_DIR = DATA_DIR / "chunks"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
CACHE_DIR = DATA_DIR / "cache"
PROCESSED_DIR = DATA_DIR / "processed"
EVALUATION_DIR = DATA_DIR / "evaluation"

# -------------------------------------------------------------------
# Raw Data Subfolders
# -------------------------------------------------------------------

RAW_PDF_DIR = RAW_DIR / "pdfs"
RAW_DOCX_DIR = RAW_DIR / "docx"
RAW_HTML_DIR = RAW_DIR / "html"
RAW_MARKDOWN_DIR = RAW_DIR / "markdown"
RAW_CSV_DIR = RAW_DIR / "csv"
RAW_IMAGE_DIR = RAW_DIR / "images"
RAW_SCANNED_PDF_DIR = RAW_DIR / "scanned_pdfs"

# -------------------------------------------------------------------
# Ensure Directories Exist
# -------------------------------------------------------------------

ALL_DIRECTORIES = [
    DATA_DIR,
    RAW_DIR,
    CLEANED_DIR,
    CHUNKS_DIR,
    EMBEDDINGS_DIR,
    CACHE_DIR,
    PROCESSED_DIR,
    EVALUATION_DIR,
    RAW_PDF_DIR,
    RAW_DOCX_DIR,
    RAW_HTML_DIR,
    RAW_MARKDOWN_DIR,
    RAW_CSV_DIR,
    RAW_IMAGE_DIR,
    RAW_SCANNED_PDF_DIR,
]


def create_directories() -> None:
    """
    Create all project directories if they do not already exist.
    """

    for directory in ALL_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)
