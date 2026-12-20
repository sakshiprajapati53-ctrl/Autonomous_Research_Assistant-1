import os
import re
import uuid
from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter()
UPLOAD_FOLDER = Path("uploads")

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB per PDF
MAX_FILES = 10
CHUNK_SIZE = 1024 * 1024  # 1 MB
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

def secure_filename(filename: str) -> str:
    """Sanitize uploaded filename"""
    filename = filename.replace("\\", "/").split("/")[-1]
    filename = re.sub(
        r"[^a-zA-Z0-9._-]",
        "_",
        filename
    )
    filename = filename.strip("._")
    if not filename:
        filename = "document"

    return filename

@router.post("/upload")
async def upload_pdfs(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="Please select at least one PDF."
        )

    if len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {MAX_FILES} PDF files can be uploaded at once."
        )

    uploaded_files = []

    for file in files:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename."
            )

        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is not a PDF."
            )

        safe_name = secure_filename(file.filename)
        if not safe_name.lower().endswith(".pdf"):
            safe_name += ".pdf"

        # Generate unique filename to avoid overwriting
        stem = Path(safe_name).stem
        unique_name = f"{stem}_{uuid.uuid4().hex[:8]}.pdf"
        file_path = UPLOAD_FOLDER / unique_name
        total_size = 0
        first_chunk = True

        try:
            with open(file_path, "xb") as destination:
                while True:
                    chunk = await file.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    total_size += len(chunk)

                    if total_size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail=f"{file.filename} exceeds the 20 MB limit."
                        )

                    # Validate actual PDF file signature
                    if first_chunk:
                        if not chunk.startswith(b"%PDF-"):
                            raise HTTPException(
                                status_code=400,
                                detail=f"{file.filename} is not a valid PDF file."
                            )
                        first_chunk = False
                    destination.write(chunk)

            if total_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"{file.filename} is empty."
                )

            uploaded_files.append({
                "filename": unique_name,
                "size_bytes": total_size
            })

        except HTTPException:
            if file_path.exists():
                file_path.unlink()
            raise

        except Exception as e:
            if file_path.exists():
                file_path.unlink()

            print(f"[UPLOAD ERROR] {file.filename}: {e}")

            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload {file.filename}."
            )

        finally:
            await file.close()

    print(f"[UPLOAD] Successfully uploaded {len(uploaded_files)} files.")

    return {
        "message": "PDF files uploaded successfully.",
        "total_files": len(uploaded_files),
        "files": uploaded_files
    }
