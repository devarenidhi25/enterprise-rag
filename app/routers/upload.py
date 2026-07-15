"""
Upload API.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

from fastapi import APIRouter, File, UploadFile

from app.schemas.upload import UploadResponse
from app.storage.file_manager import FileManager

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

    unique_name, path = await FileManager.save_file(file)

    return UploadResponse(
        filename=unique_name,
        original_filename=file.filename,
        file_size=path.stat().st_size,
        content_type=file.content_type,
        message="File uploaded successfully.",
    )
