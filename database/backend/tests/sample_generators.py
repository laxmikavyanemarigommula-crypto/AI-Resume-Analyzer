"""Helpers to generate real PDF, scanned-image PDF, and DOCX resumes for testing."""

from __future__ import annotations

import io
from pathlib import Path

import pymupdf
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


SAMPLE_RESUME_LINES = [
    "Priya Sharma",
    "Bengaluru, India | priya.sharma@example.com | +91 9876543210",
    "https://linkedin.com/in/priya-sharma | https://github.com/priyasharma",
    "",
    "PROFESSIONAL SUMMARY",
    "Computer Science graduate experienced in Python, FastAPI, React, SQL, and Docker.",
    "",
    "TECHNICAL SKILLS",
    "Languages: Python, JavaScript, SQL, HTML, CSS",
    "Frameworks: FastAPI, React, Tailwind CSS, Scikit-learn, spaCy",
    "Databases: MySQL, PostgreSQL",
    "Developer Tools & Cloud: Git, GitHub, Docker, AWS, REST API, pytest",
    "Soft Skills: Communication, Teamwork, Problem Solving, Agile",
    "",
    "WORK EXPERIENCE",
    "Software Engineer Intern — CloudNova Systems (2025 - Present)",
    "- Worked on REST API endpoints in FastAPI and MySQL, improving response latency by 30%.",
    "- Helped with automated pytest test suites and Docker CI pipelines.",
    "",
    "INTERNSHIPS",
    "Backend Developer Intern — FinEdge Labs (2024 - 2024)",
    "- Built SQL reporting scripts and Python ETL jobs for 50000+ daily records.",
    "",
    "PROJECTS",
    "AI Resume Screener — Python, spaCy, React, MySQL",
    "- Engineered an NLP skill extractor and semantic job matcher.",
    "",
    "EDUCATION",
    "B.Tech in Computer Science and Engineering, National Institute of Technology (2021 - 2025)",
    "",
    "CERTIFICATIONS",
    "AWS Certified Cloud Practitioner",
    "",
    "ACHIEVEMENTS",
    "Winner, Smart Campus Hackathon 2024",
]


def create_sample_pdf_bytes() -> bytes:
    """Generate a valid selectable-text PDF resume using ReportLab."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    y = 755
    for line in SAMPLE_RESUME_LINES:
        if y < 50:
            c.showPage()
            y = 755
        c.setFont("Helvetica-Bold" if line.isupper() and line else "Helvetica", 10)
        c.drawString(48, y, line)
        y -= 16
    c.save()
    return buffer.getvalue()


def create_scanned_pdf_bytes() -> bytes:
    """Generate a valid PDF containing an embedded raster image and ZERO text layer."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    # Create a tiny solid PNG/pixmap and insert as an image to mimic a scanned page
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 200), 0)
    pix.clear_with(245)
    page.insert_image(pymupdf.Rect(50, 50, 500, 750), pixmap=pix)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def create_sample_docx_bytes() -> bytes:
    """Generate a valid DOCX resume with paragraphs and a skills table."""
    doc = Document()
    doc.add_heading("Rohan Verma", level=1)
    doc.add_paragraph("rohan.verma@example.com | +1 555-234-5678 | github.com/rohanverma")
    doc.add_heading("Summary", level=2)
    doc.add_paragraph(
        "Full Stack Developer with 2 years of experience building React, Node.js, Python, and MySQL applications."
    )
    doc.add_heading("Experience", level=2)
    doc.add_paragraph("Full Stack Engineer — BrightTech (2024 - Present)")
    doc.add_paragraph("Responsible for developing REST APIs in FastAPI and React dashboards with Tailwind CSS.")
    doc.add_heading("Skills", level=2)
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Languages & Frameworks"
    table.cell(0, 1).text = "Python, JavaScript, TypeScript, React, FastAPI, Node.js"
    table.cell(1, 0).text = "Databases & Cloud"
    table.cell(1, 1).text = "MySQL, PostgreSQL, Docker, AWS, Git, Communication"
    doc.add_heading("Education", level=2)
    doc.add_paragraph("Bachelor of Science in Computer Science (2020 - 2024)")

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
