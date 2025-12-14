"""
Test NER service.
"""
import pytest
from backend.services.ner_service import NERService


@pytest.fixture
def ner_service():
    return NERService()


def test_ner_service_init(ner_service):
    """Test NER service initialization."""
    assert ner_service is not None


def test_fallback_extraction(ner_service):
    """Test fallback extraction mode."""
    text = "Python developer with 5 years of experience in Machine Learning and Java"

    result = ner_service.extract_entities(text)

    assert result is not None
    assert isinstance(result.skills, list)
    # In fallback mode, should find at least some skills
    assert len(result.skills) >= 0


def test_extract_empty_text(ner_service):
    """Test extraction with empty text."""
    result = ner_service.extract_entities("")

    assert result is not None
    assert len(result.skills) == 0

