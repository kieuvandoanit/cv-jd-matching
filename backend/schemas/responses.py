"""
Pydantic schemas for API responses and requests.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class Skill(BaseModel):
    """Skill entity model."""
    text: str = Field(..., description="Skill name")
    category: str = Field(..., description="Skill category (HARD_SKILL, SOFT_SKILL, etc.)")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence score")


class Entity(BaseModel):
    """Generic entity model."""
    text: str
    type: str
    confidence: float = 1.0


class ExtractedInfo(BaseModel):
    """Extracted information from CV/JD."""
    skills: List[Skill] = []
    experience: List[Entity] = []
    education: List[Entity] = []
    other_entities: List[Entity] = []
    raw_text: Optional[str] = None


class MatchDetail(BaseModel):
    """Detailed match information for a single skill."""
    skill: str
    cv_has: bool
    jd_requires: bool
    similarity: Optional[float] = None


class MatchResult(BaseModel):
    """Complete matching result."""
    match_score: float = Field(..., ge=0.0, le=100.0, description="Overall match score (0-100)")

    # Skills breakdown
    cv_skills: List[Skill] = Field(default_factory=list, description="Skills found in CV")
    jd_requirements: List[Skill] = Field(default_factory=list, description="Skills required in JD")

    matched_skills: List[Skill] = Field(default_factory=list, description="Skills that match")
    missing_skills: List[Skill] = Field(default_factory=list, description="JD requires but CV lacks")
    extra_skills: List[Skill] = Field(default_factory=list, description="CV has but JD doesn't require")

    # Additional info
    match_details: Optional[List[MatchDetail]] = None
    recommendations: List[str] = Field(default_factory=list, description="Suggestions for improvement")

    # Metadata
    cv_filename: Optional[str] = None
    jd_filename: Optional[str] = None
    processed_at: datetime = Field(default_factory=datetime.now)


class FileUploadResponse(BaseModel):
    """Response after file upload."""
    file_id: str = Field(..., description="Unique file identifier")
    filename: str
    file_type: str  # 'cv' or 'jd'
    file_size: int
    uploaded_at: datetime = Field(default_factory=datetime.now)
    message: str = "File uploaded successfully"


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    code: int = 400


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    app_name: str
    version: str
    model_loaded: bool
    timestamp: datetime = Field(default_factory=datetime.now)


class MatchRequest(BaseModel):
    """Request for matching CV and JD."""
    cv_file_id: Optional[str] = None
    jd_file_id: Optional[str] = None
    cv_text: Optional[str] = None
    jd_text: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "cv_file_id": "cv_123456",
                "jd_file_id": "jd_789012"
            }
        }


class MatchHistory(BaseModel):
    """Match history record."""
    id: int
    cv_filename: str
    jd_filename: str
    match_score: float
    created_at: datetime
    result: Optional[Dict[str, Any]] = None

