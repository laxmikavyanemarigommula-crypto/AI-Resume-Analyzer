"""PDF, scanned PDF, DOCX extraction, and NLP resume parsing tests."""

from __future__ import annotations

from app.nlp.resume_parser import parse_resume
from app.nlp.text_extractor import extract_text_from_docx, extract_text_from_pdf
from tests.sample_generators import (
    create_sample_docx_bytes,
    create_sample_pdf_bytes,
    create_scanned_pdf_bytes,
)


def test_pdf_extraction_and_resume_parsing(tmp_path):
    pdf_path = tmp_path / "priya_resume.pdf"
    pdf_path.write_bytes(create_sample_pdf_bytes())

    extraction = extract_text_from_pdf(pdf_path)
    assert extraction.status == "success"
    assert extraction.word_count > 50
    assert "Priya Sharma" in extraction.raw_text

    parsed = parse_resume(extraction.raw_text)
    assert parsed["candidate_info"]["name"] == "Priya Sharma"
    assert parsed["contact_info"]["email"] == "priya.sharma@example.com"
    assert "linkedin.com/in/priya-sharma" in (parsed["contact_info"]["linkedin"] or "")
    assert "github.com/priyasharma" in (parsed["contact_info"]["github"] or "")
    assert parsed["education"]
    assert parsed["projects"]
    assert parsed["certifications"]
    assert parsed["achievements"]

    skills_cat = parsed["all_skills_by_category"]
    assert "Python" in skills_cat["programming_languages"]
    assert "Java" not in skills_cat["programming_languages"]  # JavaScript must not false-match Java
    assert "FastAPI" in skills_cat["frameworks"]
    assert "MySQL" in skills_cat["databases"]
    assert "Docker" in skills_cat["developer_tools"]
    assert "AWS" in skills_cat["cloud_technologies"]
    assert "Communication" in skills_cat["soft_skills"]


def test_scanned_pdf_triggers_ocr_required_gracefully(tmp_path):
    scanned_path = tmp_path / "scanned_resume.pdf"
    scanned_path.write_bytes(create_scanned_pdf_bytes())

    extraction = extract_text_from_pdf(scanned_path)
    assert extraction.status == "ocr_required"
    assert "ocr" in extraction.message.lower()


def test_docx_extraction_including_tables(tmp_path):
    docx_path = tmp_path / "rohan_resume.docx"
    docx_path.write_bytes(create_sample_docx_bytes())

    extraction = extract_text_from_docx(docx_path)
    assert extraction.status == "success"
    assert "Rohan Verma" in extraction.raw_text
    assert "TypeScript" in extraction.raw_text

    parsed = parse_resume(extraction.raw_text)
    assert parsed["contact_info"]["email"] == "rohan.verma@example.com"
    assert "TypeScript" in parsed["all_skills_by_category"]["programming_languages"]
    assert "FastAPI" in parsed["all_skills_by_category"]["frameworks"]
    # Non-fabrication check: certifications were NOT in Rohan's DOCX
    assert parsed["certifications"] == []
