"""Application configuration loaded cleanly from environment variables."""

from __future__ import annotations

import logging
import os
import secrets
from functools import lru_cache
from pathlib import Path
from typing import List
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Typed application settings with safe defaults and zero hardcoded secrets."""

    APP_NAME: str = "SkillLens AI — Resume Analyzer & Career Recommendation System"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = False

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Primary MySQL connection settings (configured in .env)
    # Option A: Full SQLAlchemy URL (e.g., mysql+pymysql://root:pass@127.0.0.1:3306/ai_resume_analyzer)
    DATABASE_URL: str = ""
    # Option B: Individual MySQL credentials (automatically URL-encoded for special characters)
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "ai_resume_analyzer"

    # JWT Security
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # File upload constraints
    MAX_UPLOAD_SIZE_MB: int = 5
    UPLOAD_DIR: str = "uploads"

    # NLP & AI configuration
    SPACY_MODEL: str = "en_core_web_sm"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    ENABLE_SEMANTIC_EMBEDDINGS: bool = True

    # Optional Anthropic Claude API key
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-3-5-sonnet-latest"

    model_config = SettingsConfigDict(
        env_file=(str(BASE_DIR / ".env"), str(BASE_DIR.parent / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return max(1, self.MAX_UPLOAD_SIZE_MB) * 1024 * 1024

    @property
    def upload_path(self) -> Path:
        path = Path(self.UPLOAD_DIR)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def effective_database_url(self) -> str:
        """Resolve database URL from DATABASE_URL or DB_* credentials, falling back to SQLite only when unconfigured."""
        url = (self.DATABASE_URL or "").strip()
        if url and "CHANGE_ME" not in url:
            return url

        pw = (self.DB_PASSWORD or "").strip()
        if pw and "CHANGE_ME" not in pw:
            encoded_user = quote_plus(self.DB_USER.strip() or "root")
            encoded_pw = quote_plus(pw)
            db_name = (self.DB_NAME or "ai_resume_analyzer").strip()
            return (
                f"mysql+pymysql://{encoded_user}:{encoded_pw}"
                f"@{self.DB_HOST.strip()}:{self.DB_PORT}/{db_name}?charset=utf8mb4"
            )

        sqlite_path = (BASE_DIR / "resume_analyzer.db").as_posix()
        return f"sqlite:///{sqlite_path}"

    @property
    def is_mysql(self) -> bool:
        return self.effective_database_url.startswith("mysql")

    @property
    def effective_jwt_secret(self) -> str:
        secret = (self.JWT_SECRET_KEY or "").strip()
        if not secret or "CHANGE_ME" in secret:
            return _DEV_EPHEMERAL_SECRET
        return secret

    @property
    def claude_enabled(self) -> bool:
        key = (self.ANTHROPIC_API_KEY or "").strip()
        return bool(key and not key.startswith("YOUR_") and "CHANGE_ME" not in key)


_DEV_EPHEMERAL_SECRET: str = os.environ.get("_SKILLLENS_DEV_SECRET") or secrets.token_urlsafe(48)
os.environ["_SKILLLENS_DEV_SECRET"] = _DEV_EPHEMERAL_SECRET


@lru_cache
def get_settings() -> Settings:
    return Settings()
