"""
Main FastAPI application.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pathlib import Path
from loguru import logger
import sys

from backend.config import settings
from backend.schemas.responses import HealthResponse
from backend.api.routers import upload, matching
from backend.services.ner_service import ner_service


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL
)
logger.add(
    settings.LOG_FILE,
    rotation="10 MB",
    retention="7 days",
    level=settings.LOG_LEVEL
)


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(upload.router)
app.include_router(matching.router)


# Serve static files and frontend
if settings.FRONTEND_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=str(settings.FRONTEND_DIR / "static")),
        name="static"
    )


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Upload directory: {settings.UPLOAD_DIR}")
    logger.info(f"Frontend directory: {settings.FRONTEND_DIR}")

    # Check if NER model is loaded
    if ner_service.model is not None:
        logger.info("✓ NER model loaded successfully")
    else:
        logger.warning("⚠ NER model not loaded - using fallback mode")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("Shutting down application...")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve main page."""
    index_file = settings.FRONTEND_DIR / "index.html"

    if index_file.exists():
        return FileResponse(index_file)
    else:
        return HTMLResponse("""
        <html>
            <head><title>CV-JD Matcher</title></head>
            <body>
                <h1>CV-JD Skills Matcher API</h1>
                <p>Welcome to the CV-JD Skills Matching API!</p>
                <ul>
                    <li><a href="/api/docs">API Documentation (Swagger)</a></li>
                    <li><a href="/api/redoc">API Documentation (ReDoc)</a></li>
                    <li><a href="/api/health">Health Check</a></li>
                </ul>
            </body>
        </html>
        """)


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.

    Returns:
        HealthResponse with system status
    """
    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        model_loaded=ner_service.model is not None
    )


@app.get("/results", response_class=HTMLResponse)
async def results_page():
    """Serve results page."""
    results_file = settings.FRONTEND_DIR / "results.html"

    if results_file.exists():
        return FileResponse(results_file)
    else:
        return HTMLResponse("<h1>Results page not found</h1>")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

