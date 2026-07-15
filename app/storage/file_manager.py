"""
File storage utilities.

Author: Nidhi Devare
Project: Enterprise RAG Backend
"""

import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile

from app.core.paths import RAW_DIR


class FileManager:
    """
    Handles saving uploaded files.
    """

    @staticmethod
    async def save_file(file: UploadFile) -> tuple[str, Path]:
        """
        Save an uploaded file using a unique filename.

        Args:
            file: Uploaded file.

        Returns:
            Tuple containing:
            - unique filename
            - full saved path
        """

        extension = Path(file.filename).suffix.lower()

        unique_filename = f"{uuid.uuid4()}{extension}"

        save_path = RAW_DIR / unique_filename

        async with aiofiles.open(save_path, "wb") as out_file:
            content = await file.read()
            await out_file.write(content)

        return unique_filename, save_path
