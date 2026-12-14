"""Health and system capability endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import engine, get_db
from app.nlp.resume_parser import get_spacy_nlp

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    nlp = get_spacy_nlp()

    db_connected = False
    try:
        db.execute(text("SELECT 1"))
        db_connected = True
    except Exception:
        db_connected = False

    return {
        "status": "ok" if db_connected else "degraded",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database_dialect": engine.dialect.name,
        "database_connected": db_connected,
        "spacy_ner_loaded": nlp.has_pipe("ner"),
        "claude_api_configured": settings.claude_enabled,
        "max_upload_size_mb": settings.MAX_UPLOAD_SIZE_MB,
    }
