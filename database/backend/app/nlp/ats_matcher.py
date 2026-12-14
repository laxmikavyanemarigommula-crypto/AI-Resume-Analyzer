"""Explainable ATS compatibility scoring engine using NLP, Sentence Transformers, and Scikit-learn."""

from __future__ import annotations

import logging
import re
from functools import lru_cache
from typing import Any, Dict, List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import get_settings
from app.nlp.skill_taxonomy import flatten_skills

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _load_sentence_transformer(model_name: str):
    """Attempt to load SentenceTransformer once; return None if offline or unavailable."""
    try:
        from sentence_transformers import SentenceTransformer

        try:
            return SentenceTransformer(model_name, local_files_only=True)
        except Exception:
            return SentenceTransformer(model_name)
    except Exception as exc:
        logger.warning(
            "SentenceTransformer '%s' unavailable (%s); falling back to TF-IDF cosine similarity.",
            model_name,
            exc,
        )
        return None


def compute_semantic_similarity(resume_text: str, jd_text: str) -> Tuple[float, str]:
    """Return semantic similarity (0-100) and the method name used."""
    if not resume_text.strip() or not jd_text.strip():
        return 0.0, "none"

    settings = get_settings()
    model = _load_sentence_transformer(settings.EMBEDDING_MODEL) if settings.ENABLE_SEMANTIC_EMBEDDINGS else None
    if model is not None:
        try:
            embeddings = model.encode([resume_text[:4000], jd_text[:4000]], normalize_embeddings=True)
            sim = float((embeddings[0] * embeddings[1]).sum())
            # MiniLM cosine similarity for related resumes typically falls in 0.25-0.85; scale cleanly to 0-100
            scaled = max(0.0, min(100.0, (sim * 115.0)))
            return round(scaled, 1), f"sentence-transformers ({settings.EMBEDDING_MODEL})"
        except Exception as exc:
            logger.warning("Embedding inference failed (%s); falling back to TF-IDF.", exc)

    # Reliable Scikit-learn TF-IDF cosine similarity fallback
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3000)
    matrix = vectorizer.fit_transform([resume_text, jd_text])
    sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    scaled = max(0.0, min(100.0, sim * 145.0))
    return round(scaled, 1), "scikit-learn TF-IDF cosine similarity"


def _compute_experience_score(parsed_resume: Dict[str, Any], parsed_jd: Dict[str, Any], resume_text: str) -> float:
    candidate_years = parsed_resume.get("candidate_info", {}).get("estimated_years_experience")
    exp_entries = parsed_resume.get("work_experience") or []
    internships = parsed_resume.get("internships") or []
    projects = parsed_resume.get("projects") or []

    min_req = parsed_jd.get("min_years_experience")

    if min_req is None:
        # Entry-level or unspecified years: reward real experience, internships, or projects
        if exp_entries or (candidate_years and candidate_years >= 1):
            return 88.0
        if internships or len(projects) >= 2:
            return 78.0
        if projects or len(resume_text.split()) > 150:
            return 65.0
        return 45.0

    if min_req == 0:
        return 90.0 if (exp_entries or internships or projects) else 65.0

    if candidate_years is not None:
        ratio = min(1.0, candidate_years / max(1.0, float(min_req)))
        return round(40.0 + 60.0 * ratio, 1)

    # No explicit years extracted, infer conservatively from sections
    if len(exp_entries) >= 3:
        return 75.0
    if internships or len(projects) >= 2:
        return 58.0
    return 40.0


def _compute_education_score(parsed_resume: Dict[str, Any], parsed_jd: Dict[str, Any], resume_text: str) -> float:
    edu_entries = parsed_resume.get("education") or []
    certs = parsed_resume.get("certifications") or []
    jd_quals = parsed_jd.get("qualifications") or []

    if not jd_quals:
        return 85.0 if edu_entries else (65.0 if certs else 50.0)

    if not edu_entries:
        return 45.0 if certs else 30.0

    resume_edu_text = " ".join(edu_entries + certs + [resume_text[:1000]]).lower()
    jd_qual_text = " ".join(jd_quals).lower()

    # Check degree/field overlap
    checks = ["bachelor", "b.tech", "b.e", "b.sc", "master", "m.tech", "m.sc", "mba", "ph.d",
              "computer science", "information technology", "software", "engineering", "data science"]
    relevant_hits = sum(1 for term in checks if term in jd_qual_text and term in resume_edu_text)
    if relevant_hits >= 2:
        return 95.0
    if relevant_hits == 1:
        return 82.0
    return 68.0


def evaluate_ats_compatibility(
    resume_text: str,
    parsed_resume: Dict[str, Any],
    jd_text: str,
    parsed_jd: Dict[str, Any],
) -> Dict[str, Any]:
    """Calculate an explainable, weighted compatibility estimate between resume and job description."""
    resume_skills_cat = parsed_resume.get("all_skills_by_category") or {}
    resume_skills = set(flatten_skills(resume_skills_cat))

    req_skills = parsed_jd.get("required_skills") or []
    pref_skills = parsed_jd.get("preferred_skills") or []
    all_target_skills = list(dict.fromkeys(req_skills + pref_skills))

    matched_skills = [s for s in all_target_skills if s in resume_skills]
    missing_skills = [s for s in all_target_skills if s not in resume_skills]

    # Weighted skill match (required=1.0, preferred=0.5)
    if all_target_skills:
        total_weight = sum(1.0 for _ in req_skills) + sum(0.5 for s in pref_skills if s not in req_skills)
        matched_weight = sum(1.0 for s in req_skills if s in resume_skills) + sum(
            0.5 for s in pref_skills if s not in req_skills and s in resume_skills
        )
        skills_score = round((matched_weight / max(0.5, total_weight)) * 100.0, 1)
    else:
        skills_score = 70.0 if resume_skills else 35.0

    # Keyword coverage
    jd_keywords = parsed_jd.get("keywords") or []
    resume_lower = resume_text.lower()
    matched_keywords = [kw for kw in jd_keywords if re.search(r"\b" + re.escape(kw.lower()) + r"\b", resume_lower)]
    missing_keywords = [kw for kw in jd_keywords if kw not in matched_keywords]

    if jd_keywords:
        keyword_score = round((len(matched_keywords) / len(jd_keywords)) * 100.0, 1)
    else:
        keyword_score = 65.0

    semantic_score, semantic_method = compute_semantic_similarity(resume_text, jd_text)
    experience_score = _compute_experience_score(parsed_resume, parsed_jd, resume_text)
    education_score = _compute_education_score(parsed_resume, parsed_jd, resume_text)

    # Composite weighted score
    overall_score = round(
        (0.35 * skills_score)
        + (0.25 * semantic_score)
        + (0.20 * keyword_score)
        + (0.12 * experience_score)
        + (0.08 * education_score),
        1,
    )
    overall_score = max(0.0, min(100.0, overall_score))

    improvement_areas: List[str] = []
    if skills_score < 70 and missing_skills:
        improvement_areas.append(
            f"Missing {len(missing_skills)} target skill(s) mentioned in the job description: "
            + ", ".join(missing_skills[:6])
            + ("..." if len(missing_skills) > 6 else "")
        )
    if keyword_score < 60 and missing_keywords:
        improvement_areas.append(
            "Low domain keyword coverage—incorporate authentic terminology from the job posting where it reflects your real work."
        )
    if semantic_score < 60:
        improvement_areas.append(
            "Moderate semantic alignment—tailor your summary and project bullet points to mirror the role's core responsibilities."
        )
    if not parsed_resume.get("summary"):
        improvement_areas.append("Missing a dedicated Professional Summary / Objective section at the top of your resume.")
    if not parsed_resume.get("projects") and not parsed_resume.get("work_experience"):
        improvement_areas.append("No structured Work Experience or Projects section detected—add measurable project outcomes.")
    if experience_score < 65:
        improvement_areas.append("Experience section may appear light relative to the job requirements—highlight internships, projects, and impact metrics.")

    score_explanation = (
        f"Estimated Compatibility Score ({overall_score:.1f}%): Computed transparently from Skills Match "
        f"({skills_score:.1f}%, 35% weight), Semantic Similarity via {semantic_method} "
        f"({semantic_score:.1f}%, 25% weight), Keyword Coverage ({keyword_score:.1f}%, 20% weight), "
        f"Experience Relevance ({experience_score:.1f}%, 12% weight), and Education Relevance "
        f"({education_score:.1f}%, 8% weight). Disclaimer: This is an estimated compatibility score "
        "produced by local NLP algorithms for educational guidance—it does not represent an official "
        "score from any employer's proprietary Applicant Tracking System (ATS)."
    )

    return {
        "overall_score": overall_score,
        "skills_score": skills_score,
        "keyword_score": keyword_score,
        "semantic_score": semantic_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "score_explanation": score_explanation,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "improvement_areas": improvement_areas,
        "semantic_method": semantic_method,
    }
