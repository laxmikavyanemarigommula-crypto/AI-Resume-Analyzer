"""Database configuration, MySQL URL building, SQLite fallback, and MySQL DDL tests."""

from __future__ import annotations

from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateTable

from app.config import Settings, get_settings
from app.database import Base


def test_mysql_url_built_from_individual_credentials_with_special_chars(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("DB_HOST", "127.0.0.1")
    monkeypatch.setenv("DB_PORT", "3306")
    monkeypatch.setenv("DB_USER", "app_user")
    monkeypatch.setenv("DB_PASSWORD", "P@ss:word#2026!")
    monkeypatch.setenv("DB_NAME", "ai_resume_analyzer")

    s = Settings(_env_file=None)
    assert s.is_mysql is True
    assert s.effective_database_url == (
        "mysql+pymysql://app_user:P%40ss%3Aword%232026%21@127.0.0.1:3306/ai_resume_analyzer?charset=utf8mb4"
    )


def test_explicit_database_url_takes_precedence(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "mysql+pymysql://custom:secret@localhost:3306/custom_db",
    )
    monkeypatch.setenv("DB_PASSWORD", "ignored")
    s = Settings(_env_file=None)
    assert s.is_mysql is True
    assert s.effective_database_url == "mysql+pymysql://custom:secret@localhost:3306/custom_db"


def test_sqlite_fallback_when_mysql_unconfigured(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("DB_PASSWORD", "CHANGE_ME")
    s = Settings(_env_file=None)
    assert s.is_mysql is False
    assert s.effective_database_url.startswith("sqlite:///")


def test_all_orm_models_compile_to_valid_mysql_ddl():
    from app import models  # noqa: F401

    expected_tables = {
        "users",
        "resumes",
        "extracted_skills",
        "job_descriptions",
        "resume_analyses",
        "recommendations",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))

    mysql_dialect = mysql.dialect()
    for table_name in expected_tables:
        table = Base.metadata.tables[table_name]
        ddl = str(CreateTable(table).compile(dialect=mysql_dialect))
        assert f"CREATE TABLE {table_name}" in ddl
        if table_name in {"resumes", "job_descriptions"}:
            assert "LONGTEXT" in ddl
    get_settings.cache_clear()
