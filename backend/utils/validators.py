"""
Input validation utilities.
"""
import os
import magic
from pathlib import Path
from typing import Tuple
from fastapi import UploadFile, HTTPException


def validate_file_size(file: UploadFile, max_size: int) -> bool:
    """
    Validate file size.

    Args:
        file: Uploaded file
        max_size: Maximum allowed size in bytes

    Returns:
        True if valid

    Raises:
        HTTPException if file too large
    """
    # Read file to get size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {max_size / (1024*1024):.1f}MB"
        )

    return True


def validate_file_extension(filename: str, allowed_extensions: list) -> bool:
    """
    Validate file extension.

    Args:
        filename: File name
        allowed_extensions: List of allowed extensions

    Returns:
        True if valid

    Raises:
        HTTPException if invalid extension
    """
    ext = Path(filename).suffix.lower().lstrip('.')

    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        )

    return True


def validate_pdf_file(file: UploadFile) -> bool:
    """
    Validate that file is actually a PDF.

    Args:
        file: Uploaded file

    Returns:
        True if valid PDF

    Raises:
        HTTPException if not a valid PDF
    """
    # Read first few bytes
    file.file.seek(0)
    header = file.file.read(1024)
    file.file.seek(0)

    # Check PDF magic number
    if not header.startswith(b'%PDF'):
        raise HTTPException(
            status_code=400,
            detail="File is not a valid PDF"
        )

    return True


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = os.path.basename(filename)

    # Remove dangerous characters
    filename = filename.replace('..', '')
    filename = ''.join(c for c in filename if c.isalnum() or c in '._- ')

    return filename


def validate_and_sanitize_file(
    file: UploadFile,
    max_size: int,
    allowed_extensions: list
) -> Tuple[bool, str]:
    """
    Complete file validation and sanitization.

    Args:
        file: Uploaded file
        max_size: Maximum file size in bytes
        allowed_extensions: List of allowed extensions

    Returns:
        Tuple of (is_valid, sanitized_filename)

    Raises:
        HTTPException if validation fails
    """
    # Sanitize filename first
    clean_filename = sanitize_filename(file.filename)

    # Validate extension
    validate_file_extension(clean_filename, allowed_extensions)

    # Validate size
    validate_file_size(file, max_size)

    # Validate PDF
    validate_pdf_file(file)

    return True, clean_filename


def validate_text_input(text: str, min_length: int = 10, max_length: int = 100000) -> bool:
    """
    Validate text input.

    Args:
        text: Input text
        min_length: Minimum length
        max_length: Maximum length

    Returns:
        True if valid

    Raises:
        HTTPException if invalid
    """
    if not text or not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    text_length = len(text)

    if text_length < min_length:
        raise HTTPException(
            status_code=400,
            detail=f"Text too short. Minimum length is {min_length} characters"
        )

    if text_length > max_length:
        raise HTTPException(
            status_code=400,
            detail=f"Text too long. Maximum length is {max_length} characters"
        )

    return True

