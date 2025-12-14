"""
Tests for matching service.
"""
import pytest
from backend.services.matching_service import MatchingService
from backend.schemas.responses import Skill, ExtractedInfo


@pytest.fixture
def matching_service():
    return MatchingService()


def test_matching_service_init(matching_service):
    """Test matching service initialization."""
    assert matching_service is not None


def test_calculate_match(matching_service):
    """Test matching calculation."""
    # Sample CV skills
    cv_skills = [
        Skill(text="Python", category="hard_skill", confidence=1.0),
        Skill(text="Java", category="hard_skill", confidence=1.0),
        Skill(text="Communication", category="soft_skill", confidence=1.0),
    ]

    # Sample JD skills
    jd_skills = [
        Skill(text="Python", category="hard_skill", confidence=1.0),
        Skill(text="JavaScript", category="hard_skill", confidence=1.0),
    ]

    cv_info = ExtractedInfo(skills=cv_skills)
    jd_info = ExtractedInfo(skills=jd_skills)

    result = matching_service.calculate_match(cv_info, jd_info)

    assert result.match_score >= 0
    assert result.match_score <= 100
    assert len(result.matched_skills) > 0
    assert len(result.cv_skills) == 3
    assert len(result.jd_requirements) == 2

