"""NLP-based resume section and entity parser (strictly non-fabricating)."""

from __future__ import annotations

import logging
import re
from functools import lru_cache
from typing import Any, Dict, List, Optional

import spacy

from app.config import get_settings
from app.nlp.skill_taxonomy import CATEGORY_LABELS, extract_skills_from_text

logger = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4,5}")
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_-]+/?", re.IGNORECASE)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_-]+/?", re.IGNORECASE)
URL_RE = re.compile(r"https?://[^\s,|)]+", re.IGNORECASE)
YEAR_RANGE_RE = re.compile(
    r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(19\d{2}|20\d{2})\s*[-–—to]+\s*"
    r"(?:(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(19\d{2}|20\d{2})|present|current|ongoing)",
    re.IGNORECASE,
)

SECTION_ALIASES: Dict[str, List[str]] = {
    "summary": ["summary", "professional summary", "profile", "objective", "career objective", "about me"],
    "education": ["education", "academic background", "academics", "qualifications"],
    "experience": ["experience", "work experience", "professional experience", "employment history", "work history"],
    "internships": ["internship", "internships", "industrial training", "training"],
    "projects": ["projects", "academic projects", "personal projects", "key projects", "selected projects"],
    "skills": ["skills", "technical skills", "core competencies", "technologies", "tech stack", "skills & tools"],
    "certifications": ["certifications", "certificates", "licenses & certifications", "courses & certifications"],
    "achievements": ["achievements", "accomplishments", "awards", "honors", "honours", "publications"],
}

DEGREE_RE = re.compile(
    r"\b(b\.?\s*tech|b\.?\s*e\.?|b\.?\s*sc|bachelor(?:'s)?|m\.?\s*tech|m\.?\s*s\.?|m\.?\s*sc|master(?:'s)?|"
    r"mba|ph\.?\s*d|doctorate|associate(?:'s)?|diploma|high school)\b",
    re.IGNORECASE,
)


@lru_cache(maxsize=1)
def get_spacy_nlp():
    """Load configured spaCy pipeline with safe blank fallback if model isn't downloaded."""
    settings = get_settings()
    try:
        return spacy.load(settings.SPACY_MODEL)
    except OSError:
        logger.warning(
            "spaCy model '%s' not installed; using spacy.blank('en') with rule-based extraction.",
            settings.SPACY_MODEL,
        )
        return spacy.blank("en")


def _match_section_header(line: str) -> Optional[str]:
    clean = re.sub(r"[:\-–—|_•*]+", " ", line).strip().lower()
    if not clean or len(clean) > 45 or len(clean.split()) > 5:
        return None
    for section_key, aliases in SECTION_ALIASES.items():
        if clean in aliases:
            return section_key
    return None


def _split_into_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"header": []}
    current_section = "header"
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        matched = _match_section_header(line)
        if matched:
            current_section = matched
            sections.setdefault(current_section, [])
        else:
            sections.setdefault(current_section, []).append(line)
    return sections


def _extract_candidate_name(header_lines: List[str], full_text: str) -> Optional[str]:
    """Extract candidate name from top lines or spaCy PERSON entities without inventing."""
    for line in header_lines[:5]:
        # Skip lines that are clearly email, phone, URL, or section headings
        if EMAIL_RE.search(line) or URL_RE.search(line) or LINKEDIN_RE.search(line) or GITHUB_RE.search(line):
            continue
        if sum(ch.isdigit() for ch in line) > 2:
            continue
        cleaned = re.sub(r"[|•·]", " ", line).strip()
        words = cleaned.split()
        if 2 <= len(words) <= 4 and all(w[0].isalpha() for w in words if w):
            # Avoid title words like "Resume" or "Curriculum Vitae"
            if cleaned.lower() not in {"resume", "curriculum vitae", "cv", "profile"}:
                return cleaned

    nlp = get_spacy_nlp()
    if nlp.has_pipe("ner"):
        doc = nlp(full_text[:600])
        for ent in doc.ents:
            if ent.label_ == "PERSON" and 2 <= len(ent.text.split()) <= 4:
                return ent.text.strip()
    return None


def _extract_location(header_lines: List[str], full_text: str) -> Optional[str]:
    nlp = get_spacy_nlp()
    if nlp.has_pipe("ner"):
        sample = "\n".join(header_lines[:8]) or full_text[:600]
        doc = nlp(sample)
        locations = [ent.text.strip() for ent in doc.ents if ent.label_ in {"GPE", "LOC"}]
        if locations:
            return ", ".join(dict.fromkeys(locations[:2]))
    return None


def _group_bullets_or_entries(lines: List[str]) -> List[str]:
    entries: List[str] = []
    for line in lines:
        cleaned = re.sub(r"^[•●▪▫\-–—*]+\s*", "", line).strip()
        if cleaned:
            entries.append(cleaned)
    return entries


def _estimate_experience_years(text: str, experience_lines: List[str]) -> Optional[float]:
    explicit_years = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+(?:experience|exp)", text, re.IGNORECASE)
    if explicit_years:
        try:
            return max(float(y) for y in explicit_years)
        except ValueError:
            pass

    total_years = 0.0
    source = "\n".join(experience_lines) if experience_lines else ""
    for match in YEAR_RANGE_RE.finditer(source):
        start_yr = int(match.group(1))
        end_str = match.group(2)
        end_yr = 2026 if not end_str else int(end_str)
        if 1990 <= start_yr <= end_yr <= 2026:
            total_years += max(0.5, float(end_yr - start_yr))
    return round(total_years, 1) if total_years > 0 else None


def parse_resume(raw_text: str) -> Dict[str, Any]:
    """Parse extracted resume text into structured fields without fabricating missing data."""
    if not raw_text or not raw_text.strip():
        return {
            "candidate_info": {"name": None, "location": None, "estimated_years_experience": None},
            "contact_info": {"email": None, "phone": None, "linkedin": None, "github": None, "other_urls": []},
            "summary": None,
            "education": [],
            "technical_skills": {},
            "soft_skills": [],
            "work_experience": [],
            "internships": [],
            "projects": [],
            "certifications": [],
            "achievements": [],
        }

    sections = _split_into_sections(raw_text)
    header_lines = sections.get("header", [])

    email_match = EMAIL_RE.search(raw_text)
    phone_match = PHONE_RE.search(raw_text)
    linkedin_match = LINKEDIN_RE.search(raw_text)
    github_match = GITHUB_RE.search(raw_text)
    other_urls = [
        u for u in URL_RE.findall(raw_text)
        if "linkedin.com" not in u.lower() and "github.com" not in u.lower()
    ]

    # Categorized skills across the entire resume text
    categorized_skills = extract_skills_from_text(raw_text)
    technical_skills = {
        cat: categorized_skills[cat]
        for cat in CATEGORY_LABELS
        if cat != "soft_skills" and categorized_skills.get(cat)
    }
    soft_skills = categorized_skills.get("soft_skills", [])

    # Separate internships that might be listed inside general experience if explicitly labeled
    exp_lines = sections.get("experience", [])
    intern_lines = list(sections.get("internships", []))
    work_exp_entries: List[str] = []
    for entry in _group_bullets_or_entries(exp_lines):
        if re.search(r"\bintern(ship)?\b", entry, re.IGNORECASE) and not intern_lines:
            intern_lines.append(entry)
        else:
            work_exp_entries.append(entry)

    education_entries = _group_bullets_or_entries(sections.get("education", []))
    if not education_entries:
        # Fallback: scan lines containing explicit degree keywords
        for line in raw_text.splitlines():
            s = line.strip()
            if DEGREE_RE.search(s) and len(s) < 180:
                education_entries.append(s)

    summary_lines = sections.get("summary", [])
    summary_text = " ".join(summary_lines).strip() if summary_lines else None

    estimated_years = _estimate_experience_years(raw_text, exp_lines)

    return {
        "candidate_info": {
            "name": _extract_candidate_name(header_lines, raw_text),
            "location": _extract_location(header_lines, raw_text),
            "estimated_years_experience": estimated_years,
        },
        "contact_info": {
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0).strip() if phone_match else None,
            "linkedin": linkedin_match.group(0) if linkedin_match else None,
            "github": github_match.group(0) if github_match else None,
            "other_urls": list(dict.fromkeys(other_urls[:5])),
        },
        "summary": summary_text,
        "education": education_entries,
        "technical_skills": technical_skills,
        "soft_skills": soft_skills,
        "work_experience": work_exp_entries,
        "internships": _group_bullets_or_entries(intern_lines),
        "projects": _group_bullets_or_entries(sections.get("projects", [])),
        "certifications": _group_bullets_or_entries(sections.get("certifications", [])),
        "achievements": _group_bullets_or_entries(sections.get("achievements", [])),
        "all_skills_by_category": categorized_skills,
    }
