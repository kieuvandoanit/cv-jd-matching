"""
Upload router for handling file uploads.
"""
import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from loguru import logger

from backend.config import settings
from backend.schemas.responses import FileUploadResponse
from backend.utils.validators import validate_and_sanitize_file


router = APIRouter(prefix="/api/upload", tags=["upload"])


async def save_upload_file(file: UploadFile, file_type: str) -> FileUploadResponse:
    """
    Save uploaded file and return response.

    Args:
        file: Uploaded file
        file_type: Type of file ('cv' or 'jd')

    Returns:
        FileUploadResponse
    """
    # Validate and sanitize
    is_valid, clean_filename = validate_and_sanitize_file(
        file,
        settings.MAX_FILE_SIZE,
        settings.ALLOWED_EXTENSIONS
    )

    # Generate unique file ID
    file_id = f"{file_type}_{uuid.uuid4().hex[:12]}"

    # Create filename with ID
    file_extension = Path(clean_filename).suffix
    saved_filename = f"{file_id}{file_extension}"
    file_path = settings.UPLOAD_DIR / saved_filename

    # Save file
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)

        file_size = len(content)

        logger.info(f"Saved {file_type} file: {saved_filename} ({file_size} bytes)")

        return FileUploadResponse(
            file_id=file_id,
            filename=clean_filename,
            file_type=file_type,
            file_size=file_size
        )

    except Exception as e:
        logger.error(f"Error saving file: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )


@router.post("/cv", response_model=FileUploadResponse)
async def upload_cv(file: UploadFile = File(...)):
    """
    Upload CV file.

    Args:
        file: PDF file

    Returns:
        FileUploadResponse with file info
    """
    logger.info(f"Uploading CV: {file.filename}")
    return await save_upload_file(file, "cv")


@router.post("/jd", response_model=FileUploadResponse)
async def upload_jd(file: UploadFile = File(...)):
    """
    Upload Job Description file.

    Args:
        file: PDF file

    Returns:
        FileUploadResponse with file info
    """
    logger.info(f"Uploading JD: {file.filename}")
    return await save_upload_file(file, "jd")


@router.post("/both")
async def upload_both(
    cv_file: UploadFile = File(...),
    jd_file: UploadFile = File(...)
):
    """
    Upload both CV and JD files.

    Args:
        cv_file: CV PDF file
        jd_file: JD PDF file

    Returns:
        Dictionary with both file responses
    """
    logger.info(f"Uploading CV and JD: {cv_file.filename}, {jd_file.filename}")

    cv_response = await save_upload_file(cv_file, "cv")
    jd_response = await save_upload_file(jd_file, "jd")

    return {
        "cv": cv_response,
        "jd": jd_response
    }


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    """
    Delete uploaded file.

    Args:
        file_id: File identifier

    Returns:
        Success message
    """
    # Find file
    matching_files = list(settings.UPLOAD_DIR.glob(f"{file_id}.*"))

    if not matching_files:
        raise HTTPException(
            status_code=404,
            detail=f"File not found: {file_id}"
        )

    # Delete file
    for file_path in matching_files:
        try:
            file_path.unlink()
            logger.info(f"Deleted file: {file_path.name}")
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete file: {str(e)}"
            )

    return {"message": "File deleted successfully", "file_id": file_id}

