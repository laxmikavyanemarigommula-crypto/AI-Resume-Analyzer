"""Standalone verification script for live MySQL connectivity, schema creation, and persistence."""

from __future__ import annotations

import io
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy import inspect, text

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import get_settings  # noqa: E402
from app.database import engine, init_db, verify_database_connection  # noqa: E402
from app.main import app  # noqa: E402
from app.models.user import User  # noqa: E402
from app.database import SessionLocal  # noqa: E402


def _build_smoke_pdf() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    lines = [
        "MySQL Smoke Test Candidate",
        "smoke.candidate@example.com | +1 555-010-2020",
        "SUMMARY",
        "Backend engineer experienced in Python, FastAPI, MySQL, SQL, Docker, and Git.",
        "SKILLS",
        "Python, FastAPI, MySQL, SQL, Docker, Git, Communication",
        "EXPERIENCE",
        "Software Developer — CloudLabs (2024 - Present)",
        "- Engineered REST APIs in FastAPI with MySQL persistence.",
        "EDUCATION",
        "B.Tech in Computer Science (2020 - 2024)",
    ]
    y = 750
    for line in lines:
        c.drawString(50, y, line)
        y -= 18
    c.save()
    return buf.getvalue()


def main() -> int:
    settings = get_settings()
    print(f"Configured effective dialect: {'mysql' if settings.is_mysql else 'sqlite'}")

    if not settings.is_mysql:
        print(
            "\nMySQL credentials are not configured yet.\n"
            "Set DB_PASSWORD (or DATABASE_URL) in .env, then re-run:\n"
            "  backend\\.venv\\Scripts\\python.exe backend\\verify_mysql.py"
        )
        return 1

    print("1. Ensuring database exists and creating tables...")
    init_db()

    dialect = verify_database_connection()
    with engine.connect() as conn:
        version = conn.execute(text("SELECT VERSION()")).scalar()
    print(f"2. Connected! Active SQLAlchemy dialect: {dialect} | MySQL version: {version}")

    inspector = inspect(engine)
    tables = sorted(inspector.get_table_names())
    print(f"3. Verified tables ({len(tables)}): {', '.join(tables)}")

    expected = {
        "users",
        "resumes",
        "extracted_skills",
        "job_descriptions",
        "resume_analyses",
        "recommendations",
    }
    missing = expected - set(tables)
    if missing:
        print(f"ERROR: Missing expected tables: {sorted(missing)}")
        return 1

    test_email = "mysql_smoke_test@example.com"
    print("4. Testing registration, login, resume upload, and analysis history persistence via FastAPI...")
    try:
        with TestClient(app) as client:
            health = client.get("/api/health").json()
            assert health["database_dialect"] == "mysql", health
            assert health["database_connected"] is True, health

            reg = client.post(
                "/api/auth/register",
                json={
                    "full_name": "MySQL Smoke User",
                    "email": test_email,
                    "password": "SmokeTestPassword123!",
                },
            )
            assert reg.status_code in (201, 409), reg.text

            login = client.post(
                "/api/auth/login",
                json={"email": test_email, "password": "SmokeTestPassword123!"},
            )
            assert login.status_code == 200, login.text
            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            up = client.post(
                "/api/resumes/upload",
                headers=headers,
                files={"file": ("mysql_smoke.pdf", _build_smoke_pdf(), "application/pdf")},
            )
            assert up.status_code == 201, up.text
            resume_id = up.json()["id"]

            analysis = client.post(
                "/api/analyses",
                headers=headers,
                json={
                    "resume_id": resume_id,
                    "job_title": "Python Backend Developer",
                    "company": "SmokeCheck Inc",
                    "job_description_text": (
                        "Seeking a Python Backend Developer with FastAPI, MySQL, SQL, Docker, and Git."
                    ),
                },
            )
            assert analysis.status_code == 201, analysis.text
            analysis_id = analysis.json()["id"]

            history = client.get("/api/analyses", headers=headers)
            assert history.status_code == 200, history.text
            assert any(item["id"] == analysis_id for item in history.json())
            print(
                f"5. Persistence verified on MySQL! Health dialect={health['database_dialect']}, "
                f"resume_id={resume_id}, analysis_id={analysis_id}"
            )
    finally:
        # Clean up smoke test user (cascades resumes, skills, jobs, analyses, recommendations)
        with SessionLocal() as db:
            user = db.query(User).filter(User.email == test_email).first()
            if user:
                for res in list(user.resumes):
                    from app.utils.file_handler import delete_stored_file

                    delete_stored_file(res.stored_filename)
                db.delete(user)
                db.commit()

    print("ALL MYSQL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
