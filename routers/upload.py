from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os

router = APIRouter()

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("/upload")
async def upload_pdfs(
    files: List[UploadFile] = File(...)
):
    uploaded_files = []

    for file in files:

        # Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename."
            )

        # Validate PDF
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is not a PDF."
            )

        # Save file
        file_path = os.path.join(
            UPLOAD_FOLDER,
            file.filename
        )

        try:

            content = await file.read()

            with open(file_path, "wb") as f:
                f.write(content)

        except Exception as e:

            raise HTTPException(
                status_code=500,
                detail=f"Failed to save {file.filename}: {str(e)}"
            )

        uploaded_files.append(file.filename)

    return {
        "message": "Files uploaded successfully",
        "files": uploaded_files
    }