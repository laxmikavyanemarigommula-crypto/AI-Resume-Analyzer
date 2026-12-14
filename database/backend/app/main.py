"""FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routes import analyses, auth, dashboard, health, jobs, resumes


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    settings.upload_path  # Ensure upload folder exists
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "AI-Powered Resume Analyzer & Career Recommendation System with explainable NLP matching, "
            "PDF/DOCX parsing, skill extraction, job role recommendations, and career roadmaps."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(resumes.router)
    app.include_router(jobs.router)
    app.include_router(analyses.router)
    app.include_router(dashboard.router)

    return app


app = create_app()

@app.get("/")
def home():
    return {
        "message": "AI Resume Analyzer API is running successfully!",
        "status": "success"
    }
