"""Pytest fixtures providing isolated test DB, upload directory, and FastAPI TestClient."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


@pytest.fixture(scope="session")
def test_app_env(tmp_path_factory):
    tmp_dir = tmp_path_factory.mktemp("skilllens_test")
    db_file = tmp_dir / "test_resume_analyzer.db"
    upload_dir = tmp_dir / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    os.environ["DATABASE_URL"] = f"sqlite:///{db_file.as_posix()}"
    os.environ["UPLOAD_DIR"] = str(upload_dir)
    os.environ["JWT_SECRET_KEY"] = "test-suite-ephemeral-secret-key-for-pytest-only-123456"
    os.environ["ENABLE_SEMANTIC_EMBEDDINGS"] = "false"  # Fast, offline-safe TF-IDF during unit tests
    os.environ["ANTHROPIC_API_KEY"] = ""

    from app.config import get_settings

    get_settings.cache_clear()
    return {"db_file": db_file, "upload_dir": upload_dir}


@pytest.fixture()
def client(test_app_env):
    from app.database import Base, engine
    from app.main import app

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestClient(app) as test_client:
        yield test_client
