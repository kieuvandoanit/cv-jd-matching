"""
Run script for the application.
"""
import uvicorn
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.config import settings

if __name__ == "__main__":
    print(f"""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║       🎯 CV-JD Skills Matcher Application               ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    
    Starting server...
    
    📍 URL: http://{settings.HOST}:{settings.PORT}
    📚 API Docs: http://{settings.HOST}:{settings.PORT}/api/docs
    📖 ReDoc: http://{settings.HOST}:{settings.PORT}/api/redoc
    
    Press CTRL+C to quit
    """)

    uvicorn.run(
        "backend.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

