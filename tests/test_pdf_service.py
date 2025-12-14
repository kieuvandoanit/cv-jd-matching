"""
Tests for PDF service.
"""
import pytest
from pathlib import Path
from backend.services.pdf_service import PDFService


@pytest.fixture
def pdf_service():
    return PDFService()


def test_pdf_service_init(pdf_service):
    """Test PDF service initialization."""
    assert pdf_service is not None


# Add more tests when you have sample PDFs
# def test_extract_text(pdf_service, sample_pdf_path):
#     text = pdf_service.extract_text_from_file(sample_pdf_path)
#     assert len(text) > 0
#     assert isinstance(text, str)

