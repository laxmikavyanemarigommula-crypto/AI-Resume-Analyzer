"""Resume document text extraction for PDF (PyMuPDF) and DOCX (python-docx)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

import pymupdf
from docx import Document


@dataclass
class ExtractionResult:
    raw_text: str
    status: str  # "success" | "ocr_required" | "partial" | "failed"
    message: str
    page_count: int
    word_count: int


def extract_text_from_pdf(file_path: Path) -> ExtractionResult:
    """Extract text from a PDF file using PyMuPDF and detect scanned/image-only PDFs."""
    try:
        doc = pymupdf.open(str(file_path))
    except Exception as exc:
        return ExtractionResult(
            raw_text="",
            status="failed",
            message=f"Could not open PDF document: {exc}",
            page_count=0,
            word_count=0,
        )

    try:
        if doc.is_encrypted:
            return ExtractionResult(
                raw_text="",
                status="failed",
                message="This PDF is password-protected or encrypted. Please upload an unlocked PDF.",
                page_count=len(doc),
                word_count=0,
            )

        page_count = len(doc)
        pages_text: List[str] = []
        image_count = 0

        for page in doc:
            text = (page.get_text("text") or "").strip()
            if text:
                pages_text.append(text)
            image_count += len(page.get_images(full=True))

        combined_text = "\n\n".join(pages_text).strip()
        alnum_chars = sum(1 for ch in combined_text if ch.isalnum())
        word_count = len(combined_text.split()) if combined_text else 0

        # Detect scanned / image-only PDFs
        if alnum_chars < 30:
            if image_count > 0 or page_count > 0:
                return ExtractionResult(
                    raw_text=combined_text,
                    status="ocr_required",
                    message=(
                        "No selectable text layer was detected in this PDF (it appears to be a scanned "
                        "document or exported image). OCR (Optical Character Recognition, e.g., Tesseract) "
                        "is required to extract text from scanned PDFs. Please export your resume as a "
                        "text-based PDF or upload a .docx file for full AI analysis."
                    ),
                    page_count=page_count,
                    word_count=word_count,
                )
            return ExtractionResult(
                raw_text="",
                status="failed",
                message="The PDF contains no readable text content.",
                page_count=page_count,
                word_count=0,
            )

        if word_count < 40:
            return ExtractionResult(
                raw_text=combined_text,
                status="partial",
                message=(
                    "Very limited selectable text was extracted. If parts of your resume are embedded as "
                    "images or graphics, OCR may be required for complete extraction."
                ),
                page_count=page_count,
                word_count=word_count,
            )

        return ExtractionResult(
            raw_text=combined_text,
            status="success",
            message="Text extracted successfully from PDF.",
            page_count=page_count,
            word_count=word_count,
        )
    finally:
        doc.close()


def extract_text_from_docx(file_path: Path) -> ExtractionResult:
    """Extract paragraphs and table text from a Word (.docx) document."""
    try:
        doc = Document(str(file_path))
    except Exception as exc:
        return ExtractionResult(
            raw_text="",
            status="failed",
            message=f"Could not read DOCX document: {exc}",
            page_count=1,
            word_count=0,
        )

    blocks: List[str] = []
    for para in doc.paragraphs:
        line = (para.text or "").strip()
        if line:
            blocks.append(line)

    # Resumes often use tables for 2-column layouts or skill matrices
    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip().replace("\n", " | ") for cell in row.cells if cell.text.strip()]
            if row_cells:
                # Avoid repeating merged cells identically adjacent
                deduped = []
                for cell_text in row_cells:
                    if not deduped or deduped[-1] != cell_text:
                        deduped.append(cell_text)
                blocks.append(" | ".join(deduped))

    combined_text = "\n".join(blocks).strip()
    word_count = len(combined_text.split()) if combined_text else 0

    if not combined_text:
        return ExtractionResult(
            raw_text="",
            status="failed",
            message="The DOCX document appears to contain no readable text.",
            page_count=1,
            word_count=0,
        )

    return ExtractionResult(
        raw_text=combined_text,
        status="success",
        message="Text extracted successfully from DOCX.",
        page_count=max(1, (word_count // 450) + 1),
        word_count=word_count,
    )


def extract_resume_text(file_path: Path, file_type: str) -> ExtractionResult:
    """Dispatch text extraction based on validated file type."""
    if file_type == "pdf":
        return extract_text_from_pdf(file_path)
    if file_type == "docx":
        return extract_text_from_docx(file_path)
    return ExtractionResult(
        raw_text="",
        status="failed",
        message=f"Unsupported file type: {file_type}",
        page_count=0,
        word_count=0,
    )
