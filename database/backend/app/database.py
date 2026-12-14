"""SQLAlchemy database engine, session factory, and lifecycle utilities."""

from __future__ import annotations

import logging
import re
from typing import Generator

import pymysql
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base declarative class for all ORM models."""


def _build_engine():
    settings = get_settings()
    db_url = settings.effective_database_url

    if db_url.startswith("sqlite"):
        logger.info("Using SQLite database at %s (configure MySQL in .env to switch).", db_url)
        engine = create_engine(
            db_url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
            future=True,
        )

        @event.listens_for(engine, "connect")
        def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine

    logger.info("Using MySQL database via SQLAlchemy (pool_pre_ping=True, pool_recycle=1800).")
    return create_engine(
        db_url,
        pool_pre_ping=True,
        pool_recycle=1800,
        pool_size=5,
        max_overflow=10,
        future=True,
    )


engine = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=Session)


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional SQLAlchemy session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_mysql_database_exists() -> None:
    """Create the target MySQL database if it does not exist yet."""
    settings = get_settings()
    if not settings.is_mysql:
        return

    parsed_url = make_url(settings.effective_database_url)
    db_name = parsed_url.database
    if not db_name or not re.match(r"^[A-Za-z0-9_]+$", db_name):
        raise ValueError(f"Invalid MySQL database name: {db_name!r}")

    conn = pymysql.connect(
        host=parsed_url.host or "127.0.0.1",
        port=parsed_url.port or 3306,
        user=parsed_url.username or "root",
        password=parsed_url.password or "",
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()
    finally:
        conn.close()


def verify_database_connection() -> str:
    """Execute a live SELECT 1 query and return the active SQLAlchemy dialect name."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return engine.dialect.name


def init_db() -> None:
    """Ensure target database exists (MySQL) and create tables if missing."""
    from app import models  # noqa: F401  Ensure all models are registered on Base.metadata

    if get_settings().is_mysql:
        ensure_mysql_database_exists()

    Base.metadata.create_all(bind=engine)
