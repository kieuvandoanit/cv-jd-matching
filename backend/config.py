"""
Application configuration using Pydantic Settings.
"""
from typing import List
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings."""

    # App info
    APP_NAME: str = "CV-JD Skills Matcher"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Match CV skills with Job Description requirements using AI"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # Paths
    BASE_DIR: Path = Path(__file__).parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    MODEL_DIR: Path = BASE_DIR.parent / "training" / "outputs" / "checkpoints" / "ner"
    FRONTEND_DIR: Path = BASE_DIR / "frontend"

    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = ["pdf"]

    # Model Settings
    MODEL_PATH: str = str(MODEL_DIR / "best_model.pt")
    MODEL_NAME: str = "bert-base-uncased"
    MAX_LENGTH: int = 256
    BATCH_SIZE: int = 16

    # Device
    DEVICE: str = "mps"  # auto-detect in service

    # CORS
    CORS_ORIGINS: List[str] = ["*"]

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "app.log"

    # Database (Optional)
    DATABASE_URL: str = "sqlite:///./cv_jd_matcher.db"

    # Matching
    SIMILARITY_THRESHOLD: float = 0.7

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()

# Ensure directories exist
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

