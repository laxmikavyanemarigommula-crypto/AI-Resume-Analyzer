"""Dashboard aggregation service."""

from __future__ import annotations

from collections import Counter
from typing import Dict, List

from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.models.resume_analysis import ResumeAnalysis
from app.models.user import User
from app.nlp.recommender import generate_career_roadmap, recommend_job_roles
from app.nlp.skill_taxonomy import CATEGORY_LABELS
from app.schemas.analysis import RecommendationResponse
from app.schemas.dashboard import DashboardResponse, ScoreTrendPoint
from app.services.analysis_service import to_analysis_summary


def get_user_dashboard(db: Session, user: User) -> DashboardResponse:
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    analyses = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .all()
    )

    total_resumes = len(resumes)
    total_analyses = len(analyses)

    if analyses:
        scores = [a.overall_score for a in analyses]
        average_score = round(sum(scores) / len(scores), 1)
        highest_score = round(max(scores), 1)
    else:
        average_score = 0.0
        highest_score = 0.0

    # Aggregate unique detected skills across user's resumes
    detected_skills: Dict[str, List[str]] = {cat: [] for cat in CATEGORY_LABELS}
    seen_per_cat: Dict[str, set] = {cat: set() for cat in CATEGORY_LABELS}
    for resume in resumes:
        for skill in resume.skills:
            seen_per_cat.setdefault(skill.category, set()).add(skill.skill_name)
    detected_skills = {
        cat: sorted(vals) for cat, vals in seen_per_cat.items() if vals
    }

    # Frequency of missing skills across analyses
    missing_counter: Counter = Counter()
    for a in analyses:
        for ms in a.missing_skills or []:
            missing_counter[ms] += 1
    top_missing_skills = [
        {"skill": skill, "count": count}
        for skill, count in missing_counter.most_common(10)
    ]

    # Score trend (chronological order for chart)
    chronological = list(reversed(analyses[:12]))
    score_trend = [
        ScoreTrendPoint(
            analysis_id=a.id,
            label=(a.job_description.title[:22] if a.job_description else f"Analysis #{a.id}"),
            date=a.created_at.strftime("%b %d"),
            overall_score=a.overall_score,
            skills_score=a.skills_score,
            semantic_score=a.semantic_score,
        )
        for a in chronological
    ]

    recent_analyses = [to_analysis_summary(a) for a in analyses[:6]]

    # Recommendations from latest analysis, or live-computed from latest parsed resume
    recommended_roles: List[RecommendationResponse] = []
    top_improvements: List[RecommendationResponse] = []
    career_roadmap: List[RecommendationResponse] = []

    if analyses:
        latest = analyses[0]
        for r in latest.recommendations:
            item = RecommendationResponse.model_validate(r)
            if r.rec_type == "job_role":
                recommended_roles.append(item)
            elif r.rec_type == "resume_improvement":
                top_improvements.append(item)
            elif r.rec_type == "career_roadmap":
                career_roadmap.append(item)
    elif resumes:
        latest_resume = resumes[0]
        parsed_resume = latest_resume.parsed_data or {}
        raw_roles = recommend_job_roles(parsed_resume, top_n=4)
        raw_roadmap = generate_career_roadmap(
            parsed_resume=parsed_resume,
            ats_result={"missing_skills": []},
            role_recommendations=raw_roles,
        )
        recommended_roles = [
            RecommendationResponse(id=idx + 1, **r) for idx, r in enumerate(raw_roles)
        ]
        career_roadmap = [
            RecommendationResponse(id=idx + 100, **r) for idx, r in enumerate(raw_roadmap)
        ]

    return DashboardResponse(
        total_resumes=total_resumes,
        total_analyses=total_analyses,
        average_score=average_score,
        highest_score=highest_score,
        detected_skills=detected_skills,
        top_missing_skills=top_missing_skills,
        recent_analyses=recent_analyses,
        score_trend=score_trend,
        recommended_roles=recommended_roles,
        top_improvements=top_improvements[:6],
        career_roadmap=career_roadmap,
    )
