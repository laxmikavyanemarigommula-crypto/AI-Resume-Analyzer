"""Job Description NLP analyzer: extracts required/preferred skills, qualifications, experience, responsibilities, and keywords."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from app.nlp.skill_taxonomy import extract_skills_from_text, flatten_skills

YEARS_EXPERIENCE_RE = re.compile(
    r"(\d+)\s*(?:\+|to\s*\d+|-\s*\d+)?\s*years?\s+(?:of\s+)?(?:relevant\s+|professional\s+|industry\s+)?experience",
    re.IGNORECASE,
)

QUALIFICATION_RE = re.compile(
    r"\b(b\.?\s*tech|b\.?\s*e\.?|b\.?\s*sc|bachelor(?:'s)?|m\.?\s*tech|m\.?\s*s\.?|master(?:'s)?|mba|"
    r"ph\.?\s*d|degree\s+in\s+[A-Za-z &]+|computer\s+science|information\s+technology|software\s+engineering|"
    r"data\s+science|certified|certification)\b",
    re.IGNORECASE,
)

PREFERRED_SECTION_RE = re.compile(
    r"\b(preferred|nice\s+to\s+have|bonus|plus|desirable|optional|good\s+to\s+have)\b",
    re.IGNORECASE,
)
REQUIRED_SECTION_RE = re.compile(
    r"\b(required|requirements|must\s+have|minimum\s+qualifications|essential|mandatory)\b",
    re.IGNORECASE,
)
RESPONSIBILITY_HEADER_RE = re.compile(
    r"\b(responsibilities|what\s+you(?:'ll|\s+will)\s+do|duties|role\s+overview|key\s+deliverables)\b",
    re.IGNORECASE,
)

ACTION_WORD_FILTER = set(ENGLISH_STOP_WORDS).union(
    {
        "job", "role", "work", "team", "company", "candidate", "looking", "seeking", "ability",
        "strong", "good", "excellent", "experience", "years", "skills", "required", "preferred",
        "responsibilities", "qualifications", "using", "build", "help", "join", "including",
        "knowledge", "understanding", "working", "plus", "must", "need", "will", "etc",
    }
)


def _extract_top_keywords(text: str, excluded_skills: List[str], limit: int = 20) -> List[str]:
    """Extract informative domain keywords and bigrams from the job description."""
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+.#/-]{2,}", text)
    freq: Dict[str, int] = {}
    excluded_lower = {s.lower() for s in excluded_skills}

    for tok in tokens:
        low = tok.lower().strip(".,;:/-")
        if len(low) < 3 or low in ACTION_WORD_FILTER or low in excluded_lower:
            continue
        if low.isdigit():
            continue
        freq[low] = freq.get(low, 0) + 1

    # Also capture common 2-word technical noun phrases
    words_lower = [re.sub(r"[^a-z0-9+.#-]", "", w.lower()) for w in text.split()]
    for i in range(len(words_lower) - 1):
        w1, w2 = words_lower[i], words_lower[i + 1]
        if (
            len(w1) >= 3
            and len(w2) >= 3
            and w1 not in ACTION_WORD_FILTER
            and w2 not in ACTION_WORD_FILTER
        ):
            bigram = f"{w1} {w2}"
            if bigram not in excluded_lower:
                freq[bigram] = freq.get(bigram, 0) + 1

    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [kw for kw, _count in ranked[:limit]]


def analyze_job_description(raw_text: str) -> Dict[str, Any]:
    """Analyze a pasted job description into structured requirements and keywords."""
    lines = [re.sub(r"^[•●▪▫\-–—*]+\s*", "", line).strip() for line in raw_text.splitlines() if line.strip()]

    required_lines: List[str] = []
    preferred_lines: List[str] = []
    responsibility_lines: List[str] = []
    qualification_lines: List[str] = []
    experience_lines: List[str] = []

    mode = "general"
    for line in lines:
        lower = line.lower()
        if PREFERRED_SECTION_RE.search(lower) and len(line.split()) <= 8:
            mode = "preferred"
            continue
        if REQUIRED_SECTION_RE.search(lower) and len(line.split()) <= 8:
            mode = "required"
            continue
        if RESPONSIBILITY_HEADER_RE.search(lower) and len(line.split()) <= 8:
            mode = "responsibilities"
            continue

        if PREFERRED_SECTION_RE.search(lower):
            preferred_lines.append(line)
        elif mode == "preferred":
            preferred_lines.append(line)
        elif mode == "responsibilities":
            responsibility_lines.append(line)
        elif mode == "required":
            required_lines.append(line)

        if QUALIFICATION_RE.search(line):
            qualification_lines.append(line)
        if YEARS_EXPERIENCE_RE.search(line) or re.search(r"\b(fresher|entry[\s-]*level|intern|senior|mid[\s-]*level)\b", lower):
            experience_lines.append(line)

    all_skills = flatten_skills(extract_skills_from_text(raw_text))
    preferred_skills = flatten_skills(extract_skills_from_text("\n".join(preferred_lines))) if preferred_lines else []

    if required_lines:
        req_detected = flatten_skills(extract_skills_from_text("\n".join(required_lines)))
        # Include remaining non-preferred skills from general text
        required_skills = sorted(set(req_detected).union(s for s in all_skills if s not in preferred_skills))
    else:
        required_skills = [s for s in all_skills if s not in preferred_skills]

    years_matches = [int(m.group(1)) for m in YEARS_EXPERIENCE_RE.finditer(raw_text)]
    min_years: Optional[int] = min(years_matches) if years_matches else None

    keywords = _extract_top_keywords(raw_text, all_skills, limit=20)

    return {
        "required_skills": required_skills,
        "preferred_skills": sorted(set(preferred_skills)),
        "all_skills": all_skills,
        "skills_by_category": extract_skills_from_text(raw_text),
        "qualifications": list(dict.fromkeys(qualification_lines[:8])),
        "experience_requirements": list(dict.fromkeys(experience_lines[:8])),
        "min_years_experience": min_years,
        "responsibilities": list(dict.fromkeys(responsibility_lines[:10])),
        "keywords": keywords,
    }
