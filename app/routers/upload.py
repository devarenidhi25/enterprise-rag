"""
Upload API.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from pathlib import Path
import uuid, json

from fastapi import APIRouter, File, HTTPException, UploadFile, Depends

from app.schemas.upload import UploadResponse
from app.storage.file_manager import FileManager
from app.core.constants import SUPPORTED_DOCUMENT_TYPES
from app.core.dependencies import get_embedder, get_qdrant_store
from app.chunking.recursive_chunker import RecursiveChunker
from app.ingestion.loaders.pdf_loader import PDFLoader
from app.ingestion.loaders.docx_loader import DOCXLoader
from app.ingestion.loaders.txt_loader import TXTLoader
from app.ingestion.loaders.markdown_loader import MarkdownLoader
from app.ingestion.loaders.csv_loader import CSVLoader
from app.ingestion.loaders.html_loader import HTMLLoader
from app.core.paths import PROCESSED_DIR
from app.llm.ollama_client import OllamaClient
from app.embeddings.models import EmbeddingRecord
from app.core.auth import get_current_user
from app.core.database import SessionLocal, DocumentRecord

router = APIRouter(
    prefix="/upload",
    tags=["Upload"],
)


@router.post(
    "",
    response_model=UploadResponse,
)
async def upload_document(
    file: UploadFile = File(...), user=Depends(get_current_user)
) -> UploadResponse:
    """
    Upload a document.
    """

    extension = Path(file.filename or "").suffix.lower()
    if extension not in SUPPORTED_DOCUMENT_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported document type.")
    document_id = str(uuid.uuid4())
    unique_name, path = await FileManager.save_file(file)
    loaders = {".pdf": PDFLoader, ".docx": DOCXLoader, ".txt": TXTLoader,
               ".md": MarkdownLoader, ".csv": CSVLoader, ".html": HTMLLoader, ".htm": HTMLLoader}
    try:
        loader = loaders.get(extension)
        if loader is None:
            raise ValueError(
                f"Processing {extension} files is not implemented yet. PDF is currently supported."
            )
        document = loader().load(path)
        document.document_id = document_id
        document.metadata.filename = file.filename or path.name
        chunks = RecursiveChunker().chunk(document)
        if not chunks:
            raise ValueError("No readable text was found in this document.")
        records = get_embedder().embed_chunks(chunks)
        store = get_qdrant_store()
        store.create_collection(get_embedder().dimension)
        summary_prompt = ("Summarize the document faithfully in 5-8 concise bullet points. Include its purpose, major topics, key entities and conclusions when present. Use only this text; do not infer missing facts.\n\n" + document.text[:24000])
        summary = OllamaClient().generate(summary_prompt).response
        summary_record = EmbeddingRecord(chunk_id=0, source_document=document.metadata.filename,
            text=summary, embedding=get_embedder().model.encode(summary, normalize_embeddings=True).tolist(),
            dimension=get_embedder().dimension, document_id=document_id, record_type="summary")
        for chunk, record in zip(chunks, records):
            record.document_id = document_id
            record.page_number = chunk.page_number
            record.section = chunk.section
        store.index_embeddings(records)
        store.index_embeddings([summary_record])
        with SessionLocal() as db:
            db.add(DocumentRecord(id=document_id,user_id=user["id"],filename=document.metadata.filename,storage_name=unique_name)); db.commit()
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        (PROCESSED_DIR / f"{document_id}.json").write_text(json.dumps({"document_id": document_id,
            "filename": document.metadata.filename, "summary": summary, "chunks": len(chunks)}), encoding="utf-8")
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not process document: {exc}") from exc

    return UploadResponse(
        filename=unique_name,
        original_filename=file.filename,
        file_size=path.stat().st_size,
        content_type=file.content_type,
        message=f"File uploaded and indexed successfully ({len(chunks)} passages).",
        document_id=document_id,
        indexed_chunks=len(chunks),
    )
