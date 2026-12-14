"""Secure file upload validation, magic-byte checking, and storage utilities."""

from __future__ import annotations

import hashlib
import io
import os
import re
import uuid
import zipfile
from pathlib import Path
from typing import Tuple

from fastapi import HTTPException, UploadFile, status

from app.config import get_settings

ALLOWED_EXTENSIONS = {".pdf": "pdf", ".docx": "docx"}
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/x-pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",  # Some browsers/clients send generic binary MIME for docx/pdf
}


def sanitize_filename(filename: str) -> str:
    """Strip directory traversal components and unsafe characters."""
    base = os.path.basename(filename or "resume")
    cleaned = re.sub(r"[^A-Za-z0-9._ -]", "_", base).strip()
    return cleaned[:200] or "resume"


def _validate_magic_bytes(file_bytes: bytes, file_type: str) -> None:
    """Verify file headers match declared PDF or DOCX format."""
    if file_type == "pdf":
        # Allow leading whitespace/BOM before %PDF-
        header = file_bytes[:1024].lstrip()
        if not header.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PDF file: file signature does not match a valid PDF document.",
            )
    elif file_type == "docx":
        if not file_bytes.startswith(b"PK\x03\x04"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid DOCX file: file signature does not match an Office Open XML archive.",
            )
        try:
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                names = set(zf.namelist())
                if "word/document.xml" not in names:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid DOCX file: missing word/document.xml payload.",
                    )
        except zipfile.BadZipFile as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Corrupted DOCX file: unable to open archive.",
            ) from exc


async def validate_and_save_upload(upload: UploadFile, user_id: int) -> Tuple[str, str, str, int, str, Path]:
    """Validate uploaded resume file and persist it safely on disk.

    Returns:
        (original_filename, stored_filename, file_type, file_size_bytes, sha256_hash, saved_path)
    """
    settings = get_settings()
    original_filename = sanitize_filename(upload.filename or "")
    ext = Path(original_filename).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload a PDF (.pdf) or Word (.docx) resume.",
        )

    file_type = ALLOWED_EXTENSIONS[ext]

    if upload.content_type and upload.content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported MIME type '{upload.content_type}'. Only PDF and DOCX files are accepted.",
        )

    max_bytes = settings.max_upload_size_bytes
    content = await upload.read(max_bytes + 1)

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    _validate_magic_bytes(content, file_type)

    file_hash = hashlib.sha256(content).hexdigest()
    stored_filename = f"user_{user_id}_{uuid.uuid4().hex}{ext}"

    upload_dir = settings.upload_path
    saved_path = (upload_dir / stored_filename).resolve()
    if upload_dir.resolve() not in saved_path.parents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid storage destination.",
        )

    saved_path.write_bytes(content)
    return original_filename, stored_filename, file_type, len(content), file_hash, saved_path


def delete_stored_file(stored_filename: str) -> None:
    """Safely remove an uploaded file from disk if it exists."""
    settings = get_settings()
    upload_dir = settings.upload_path.resolve()
    target = (upload_dir / os.path.basename(stored_filename)).resolve()
    if upload_dir in target.parents and target.exists():
        target.unlink()
