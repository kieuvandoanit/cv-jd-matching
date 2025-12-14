"""
PDF extraction service using pdfplumber.
"""
import pdfplumber
from pathlib import Path
from typing import Optional
from loguru import logger
from fastapi import HTTPException


class PDFService:
    """Service for extracting text from PDF files."""

    def __init__(self):
        """Initialize PDF service."""
        logger.info("PDFService initialized")

    def extract_text_from_file(self, file_path: Path) -> str:
        """
        Extract text from a PDF file.

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text

        Raises:
            HTTPException if extraction fails
        """
        try:
            logger.info(f"Extracting text from: {file_path}")

            if not file_path.exists():
                raise HTTPException(
                    status_code=404,
                    detail=f"File not found: {file_path}"
                )

            text_content = []

            with pdfplumber.open(file_path) as pdf:
                # Check if PDF has pages
                if not pdf.pages:
                    raise HTTPException(
                        status_code=400,
                        detail="PDF file is empty or corrupted"
                    )

                # Extract text from each page
                for page_num, page in enumerate(pdf.pages, 1):
                    logger.debug(f"Processing page {page_num}/{len(pdf.pages)}")

                    page_text = page.extract_text()

                    if page_text:
                        text_content.append(page_text)

            # Combine all pages
            full_text = '\n\n'.join(text_content)

            if not full_text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract text from PDF. File may be scanned or corrupted."
                )

            logger.info(f"Successfully extracted {len(full_text)} characters from {len(text_content)} pages")

            return full_text

        except pdfplumber.PDFSyntaxError as e:
            logger.error(f"PDF syntax error: {e}")
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file format"
            )

        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text from PDF: {str(e)}"
            )

    def extract_text_from_bytes(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF bytes.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Extracted text
        """
        import io

        try:
            text_content = []

            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)

            full_text = '\n\n'.join(text_content)

            if not full_text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract text from PDF"
                )

            return full_text

        except Exception as e:
            logger.error(f"Error extracting text from PDF bytes: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text: {str(e)}"
            )

    def get_pdf_metadata(self, file_path: Path) -> dict:
        """
        Get PDF metadata.

        Args:
            file_path: Path to PDF file

        Returns:
            Dictionary with metadata
        """
        try:
            with pdfplumber.open(file_path) as pdf:
                return {
                    'num_pages': len(pdf.pages),
                    'metadata': pdf.metadata,
                }
        except Exception as e:
            logger.error(f"Error getting PDF metadata: {e}")
            return {
                'num_pages': 0,
                'metadata': {},
            }


# Global instance
pdf_service = PDFService()

