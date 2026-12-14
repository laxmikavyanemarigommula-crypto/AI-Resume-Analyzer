"""PDF analysis report generator using ReportLab."""

from __future__ import annotations

import io
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _escape(text: str) -> str:
    return (
        (text or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def generate_analysis_pdf(analysis_data: Dict[str, Any]) -> bytes:
    """Generate a clean, structured PDF report for a resume analysis."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=5,
    )
    note_style = ParagraphStyle(
        "Note",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#475569"),
        backColor=colors.HexColor("#F8FAFC"),
        borderPadding=6,
        spaceAfter=10,
    )

    story: List[Any] = []
    story.append(Paragraph("SkillLens AI — Resume &amp; Career Analysis Report", title_style))
    meta_line = (
        f"Resume: <b>{_escape(analysis_data.get('resume_filename', ''))}</b> &nbsp;|&nbsp; "
        f"Target Job: <b>{_escape(analysis_data.get('job_title', ''))}</b>"
    )
    if analysis_data.get("company"):
        meta_line += f" at <b>{_escape(analysis_data['company'])}</b>"
    story.append(Paragraph(meta_line, subtitle_style))

    # Score Summary Table
    story.append(Paragraph("Estimated Compatibility Breakdown", section_style))
    score_rows = [
        ["Metric", "Score", "Weight / Role"],
        ["Overall Estimated Compatibility", f"{analysis_data.get('overall_score', 0):.1f}%", "Weighted Composite"],
        ["Skills Match", f"{analysis_data.get('skills_score', 0):.1f}%", "35% weight"],
        ["Keyword Coverage", f"{analysis_data.get('keyword_score', 0):.1f}%", "20% weight"],
        ["Semantic Similarity", f"{analysis_data.get('semantic_score', 0):.1f}%", "25% weight"],
        ["Experience Relevance", f"{analysis_data.get('experience_score', 0):.1f}%", "12% weight"],
        ["Education Relevance", f"{analysis_data.get('education_score', 0):.1f}%", "8% weight"],
    ]
    table = Table(score_rows, colWidths=[2.6 * inch, 1.4 * inch, 2.8 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 8))
    story.append(Paragraph(_escape(analysis_data.get("score_explanation", "")), note_style))

    # Matched & Missing Skills
    story.append(Paragraph("Skills Alignment", section_style))
    matched = ", ".join(analysis_data.get("matched_skills") or []) or "None identified"
    missing = ", ".join(analysis_data.get("missing_skills") or []) or "No critical gaps identified"
    story.append(Paragraph(f"<b>Matched Skills:</b> {_escape(matched)}", body_style))
    story.append(Paragraph(f"<b>Missing / Unlisted Target Skills:</b> {_escape(missing)}", body_style))

    # Improvement Areas
    if analysis_data.get("improvement_areas"):
        story.append(Paragraph("Key Areas Requiring Improvement", section_style))
        for area in analysis_data["improvement_areas"]:
            story.append(Paragraph(f"&bull; {_escape(area)}", body_style))

    # Resume Improvements
    if analysis_data.get("resume_improvements"):
        story.append(Paragraph("AI Resume Improvement Recommendations", section_style))
        for rec in analysis_data["resume_improvements"]:
            story.append(
                Paragraph(
                    f"<b>[{_escape(rec['category'])} | {_escape(rec['priority'].upper())}] "
                    f"{_escape(rec['title'])}:</b> {_escape(rec['description'])}",
                    body_style,
                )
            )

    # Role Recommendations
    if analysis_data.get("job_role_recommendations"):
        story.append(Paragraph("Recommended Job Roles", section_style))
        for rec in analysis_data["job_role_recommendations"]:
            story.append(
                Paragraph(
                    f"<b>{_escape(rec['title'])}:</b> {_escape(rec['description'])}",
                    body_style,
                )
            )

    # Career Roadmap
    if analysis_data.get("career_roadmap"):
        story.append(Paragraph("Career &amp; Learning Roadmap", section_style))
        for rec in analysis_data["career_roadmap"]:
            story.append(
                Paragraph(
                    f"<b>[{_escape(rec['category'])}] {_escape(rec['title'])}:</b> {_escape(rec['description'])}",
                    body_style,
                )
            )

    doc.build(story)
    return buffer.getvalue()
