"""
Upload API.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.upload import UploadResponse
from app.storage.file_manager import FileManager
from app.core.constants import SUPPORTED_DOCUMENT_TYPES
from app.core.dependencies import get_embedder, get_qdrant_store
from app.chunking.recursive_chunker import RecursiveChunker
from app.ingestion.loaders.pdf_loader import PDFLoader

router = APIRouter(
    prefix="/upload",
    tags=["Upload"],
)


@router.post(
    "",
    response_model=UploadResponse,
)
async def upload_document(
    file: UploadFile = File(...)
) -> UploadResponse:
    """
    Upload a document.
    """

    extension = Path(file.filename or "").suffix.lower()
    if extension not in SUPPORTED_DOCUMENT_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported document type.")
    unique_name, path = await FileManager.save_file(file)
    loaders = {".pdf": PDFLoader}
    try:
        loader = loaders.get(extension)
        if loader is None:
            raise ValueError(
                f"Processing {extension} files is not implemented yet. PDF is currently supported."
            )
        document = loader().load(path)
        chunks = RecursiveChunker().chunk(document)
        if not chunks:
            raise ValueError("No readable text was found in this document.")
        records = get_embedder().embed_chunks(chunks)
        store = get_qdrant_store()
        store.create_collection(get_embedder().dimension)
        store.index_embeddings(records)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not process document: {exc}") from exc

    return UploadResponse(
        filename=unique_name,
        original_filename=file.filename,
        file_size=path.stat().st_size,
        content_type=file.content_type,
        message=f"File uploaded and indexed successfully ({len(chunks)} passages).",
    )
