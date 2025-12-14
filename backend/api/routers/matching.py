"""
Matching router for CV-JD matching operations.
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
from loguru import logger

from backend.config import settings
from backend.schemas.responses import MatchResult, MatchRequest
from backend.services.pdf_service import pdf_service
from backend.services.ner_service import ner_service
from backend.services.matching_service import matching_service
from backend.utils.validators import validate_text_input


router = APIRouter(prefix="/api/match", tags=["matching"])


@router.post("", response_model=MatchResult)
async def match_cv_jd(
    cv_file: Optional[UploadFile] = File(None),
    jd_file: Optional[UploadFile] = File(None),
    cv_file_id: Optional[str] = Form(None),
    jd_file_id: Optional[str] = Form(None),
    cv_text: Optional[str] = Form(None),
    jd_text: Optional[str] = Form(None)
):
    """
    Match CV with Job Description.

    Can accept:
    - File uploads (cv_file, jd_file)
    - File IDs from previous uploads (cv_file_id, jd_file_id)
    - Raw text (cv_text, jd_text)

    Returns:
        MatchResult with detailed matching information
    """
    logger.info("Processing match request...")

    cv_content = None
    jd_content = None
    cv_filename = "CV"
    jd_filename = "JD"

    # Get CV content
    if cv_file:
        logger.info(f"Processing uploaded CV: {cv_file.filename}")
        cv_content = await cv_file.read()
        cv_content = pdf_service.extract_text_from_bytes(cv_content)
        cv_filename = cv_file.filename

    elif cv_file_id:
        logger.info(f"Processing CV file ID: {cv_file_id}")
        file_path = _find_file_by_id(cv_file_id)
        cv_content = pdf_service.extract_text_from_file(file_path)
        cv_filename = file_path.name

    elif cv_text:
        logger.info("Processing CV text")
        validate_text_input(cv_text)
        cv_content = cv_text

    else:
        raise HTTPException(
            status_code=400,
            detail="Must provide cv_file, cv_file_id, or cv_text"
        )

    # Get JD content
    if jd_file:
        logger.info(f"Processing uploaded JD: {jd_file.filename}")
        jd_content = await jd_file.read()
        jd_content = pdf_service.extract_text_from_bytes(jd_content)
        jd_filename = jd_file.filename

    elif jd_file_id:
        logger.info(f"Processing JD file ID: {jd_file_id}")
        file_path = _find_file_by_id(jd_file_id)
        jd_content = pdf_service.extract_text_from_file(file_path)
        jd_filename = file_path.name

    elif jd_text:
        logger.info("Processing JD text")
        validate_text_input(jd_text)
        jd_content = jd_text

    else:
        raise HTTPException(
            status_code=400,
            detail="Must provide jd_file, jd_file_id, or jd_text"
        )

    # Extract entities
    logger.info("Extracting entities from CV...")
    cv_info = ner_service.extract_entities(cv_content)

    logger.info("Extracting entities from JD...")
    jd_info = ner_service.extract_entities(jd_content)

    # Calculate match
    logger.info("Calculating match score...")
    result = matching_service.calculate_match(
        cv_info,
        jd_info,
        cv_filename,
        jd_filename
    )

    logger.info(f"Match complete. Score: {result.match_score:.1f}%")

    return result


@router.post("/quick", response_model=MatchResult)
async def quick_match(request: MatchRequest):
    """
    Quick match using file IDs or text.

    Args:
        request: MatchRequest with file IDs or text

    Returns:
        MatchResult
    """
    cv_content = None
    jd_content = None
    cv_filename = "CV"
    jd_filename = "JD"

    # Get CV
    if request.cv_file_id:
        file_path = _find_file_by_id(request.cv_file_id)
        cv_content = pdf_service.extract_text_from_file(file_path)
        cv_filename = file_path.name
    elif request.cv_text:
        validate_text_input(request.cv_text)
        cv_content = request.cv_text
    else:
        raise HTTPException(
            status_code=400,
            detail="Must provide cv_file_id or cv_text"
        )

    # Get JD
    if request.jd_file_id:
        file_path = _find_file_by_id(request.jd_file_id)
        jd_content = pdf_service.extract_text_from_file(file_path)
        jd_filename = file_path.name
    elif request.jd_text:
        validate_text_input(request.jd_text)
        jd_content = request.jd_text
    else:
        raise HTTPException(
            status_code=400,
            detail="Must provide jd_file_id or jd_text"
        )

    # Extract and match
    cv_info = ner_service.extract_entities(cv_content)
    jd_info = ner_service.extract_entities(jd_content)

    result = matching_service.calculate_match(
        cv_info,
        jd_info,
        cv_filename,
        jd_filename
    )

    return result


def _find_file_by_id(file_id: str) -> Path:
    """
    Find uploaded file by ID.

    Args:
        file_id: File identifier

    Returns:
        Path to file

    Raises:
        HTTPException if file not found
    """
    matching_files = list(settings.UPLOAD_DIR.glob(f"{file_id}.*"))

    if not matching_files:
        raise HTTPException(
            status_code=404,
            detail=f"File not found: {file_id}"
        )

    return matching_files[0]

