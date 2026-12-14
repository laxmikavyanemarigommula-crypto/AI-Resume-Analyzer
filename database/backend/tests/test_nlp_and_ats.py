"""Tests for JD analysis, explainable ATS matching, role matching, and career roadmap."""

from __future__ import annotations

from app.config import get_settings
from app.nlp.ats_matcher import compute_semantic_similarity, evaluate_ats_compatibility
from app.nlp.jd_analyzer import analyze_job_description
from app.nlp.recommender import (
    generate_career_roadmap,
    generate_resume_improvements,
    recommend_job_roles,
)
from app.nlp.resume_parser import parse_resume
from tests.sample_generators import SAMPLE_RESUME_LINES


SAMPLE_JD = """
Backend Python Engineer
Required:
- Bachelor's degree in Computer Science
- 1+ years of experience with Python, FastAPI, SQL, MySQL, and REST APIs
- Experience with Docker and Git
Preferred:
- Experience with Kubernetes, Redis, and AWS
Responsibilities:
- Build scalable microservices and automated unit tests using pytest.
"""


def test_jd_ats_and_recommendations_pipeline():
    resume_text = "\n".join(SAMPLE_RESUME_LINES)
    parsed_resume = parse_resume(resume_text)
    parsed_jd = analyze_job_description(SAMPLE_JD)

    assert "Python" in parsed_jd["required_skills"]
    assert "FastAPI" in parsed_jd["required_skills"]
    assert "Kubernetes" in parsed_jd["preferred_skills"]
    assert parsed_jd["min_years_experience"] == 1
    assert parsed_jd["qualifications"]

    ats = evaluate_ats_compatibility(
        resume_text=resume_text,
        parsed_resume=parsed_resume,
        jd_text=SAMPLE_JD,
        parsed_jd=parsed_jd,
    )
    assert 0 <= ats["overall_score"] <= 100
    assert "Python" in ats["matched_skills"]
    assert "Kubernetes" in ats["missing_skills"]
    assert "estimated compatibility score" in ats["score_explanation"].lower()

    improvements, provider = generate_resume_improvements(
        resume_text=resume_text,
        parsed_resume=parsed_resume,
        job_title="Backend Python Engineer",
        jd_text=SAMPLE_JD,
        ats_result=ats,
        use_claude=False,
    )
    assert provider == "local_nlp"
    assert len(improvements) >= 2
    assert any(r["category"] == "Action Verbs" for r in improvements)  # detects "Worked on" / "Helped with"

    roles = recommend_job_roles(parsed_resume, top_n=4)
    assert len(roles) == 4
    role_titles = [r["title"] for r in roles]
    assert any(t in role_titles for t in ("Python Developer", "Full Stack Developer", "Backend Developer"))

    roadmap = generate_career_roadmap(parsed_resume, ats, roles)
    assert len(roadmap) >= 3


def test_sentence_transformer_semantic_similarity(monkeypatch):
    monkeypatch.setenv("ENABLE_SEMANTIC_EMBEDDINGS", "true")
    get_settings.cache_clear()
    try:
        score, method = compute_semantic_similarity(
            "Experienced Python FastAPI and SQL developer building REST APIs.",
            "Seeking a Backend Python Engineer proficient in FastAPI, SQL, and REST APIs.",
        )
        assert score > 40.0
        assert "sentence-transformers" in method
    finally:
        monkeypatch.setenv("ENABLE_SEMANTIC_EMBEDDINGS", "false")
        get_settings.cache_clear()
