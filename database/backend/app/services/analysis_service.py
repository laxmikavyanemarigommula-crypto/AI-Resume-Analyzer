"""Job description, ATS analysis, recommendation, and comparison service."""

from __future__ import annotations

from typing import Dict, List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_description import JobDescription
from app.models.recommendation import Recommendation
from app.models.resume import Resume
from app.models.resume_analysis import ResumeAnalysis
from app.models.user import User
from app.nlp.ats_matcher import evaluate_ats_compatibility
from app.nlp.jd_analyzer import analyze_job_description
from app.nlp.recommender import (
    generate_career_roadmap,
    generate_resume_improvements,
    recommend_job_roles,
)
from app.nlp.skill_taxonomy import CATEGORY_LABELS
from app.schemas.analysis import (
    AnalysisCompareResponse,
    AnalysisCreateRequest,
    AnalysisDetailResponse,
    AnalysisSummaryResponse,
    RecommendationResponse,
)
from app.schemas.job import JobDescriptionCreateRequest


def _group_resume_skills(resume: Resume) -> Dict[str, List[str]]:
    grouped: Dict[str, List[str]] = {cat: [] for cat in CATEGORY_LABELS}
    for skill in resume.skills:
        grouped.setdefault(skill.category, []).append(skill.skill_name)
    return {cat: sorted(vals) for cat, vals in grouped.items() if vals}


def to_analysis_summary(analysis: ResumeAnalysis) -> AnalysisSummaryResponse:
    return AnalysisSummaryResponse(
        id=analysis.id,
        resume_id=analysis.resume_id,
        resume_filename=analysis.resume.original_filename if analysis.resume else "Unknown",
        job_description_id=analysis.job_description_id,
        job_title=analysis.job_description.title if analysis.job_description else "Unknown",
        company=analysis.job_description.company if analysis.job_description else None,
        overall_score=analysis.overall_score,
        skills_score=analysis.skills_score,
        keyword_score=analysis.keyword_score,
        semantic_score=analysis.semantic_score,
        experience_score=analysis.experience_score,
        education_score=analysis.education_score,
        matched_skills_count=len(analysis.matched_skills or []),
        missing_skills_count=len(analysis.missing_skills or []),
        ai_provider=analysis.ai_provider,
        created_at=analysis.created_at,
    )


def to_analysis_detail(analysis: ResumeAnalysis) -> AnalysisDetailResponse:
    recs = analysis.recommendations or []
    resume_improvements = [
        RecommendationResponse.model_validate(r) for r in recs if r.rec_type == "resume_improvement"
    ]
    job_role_recommendations = [
        RecommendationResponse.model_validate(r) for r in recs if r.rec_type == "job_role"
    ]
    career_roadmap = [
        RecommendationResponse.model_validate(r) for r in recs if r.rec_type == "career_roadmap"
    ]

    return AnalysisDetailResponse(
        id=analysis.id,
        resume_id=analysis.resume_id,
        resume_filename=analysis.resume.original_filename if analysis.resume else "Unknown",
        job_description_id=analysis.job_description_id,
        job_title=analysis.job_description.title if analysis.job_description else "Unknown",
        company=analysis.job_description.company if analysis.job_description else None,
        job_parsed_data=(analysis.job_description.parsed_data or {}) if analysis.job_description else {},
        resume_skills_by_category=_group_resume_skills(analysis.resume) if analysis.resume else {},
        overall_score=analysis.overall_score,
        skills_score=analysis.skills_score,
        keyword_score=analysis.keyword_score,
        semantic_score=analysis.semantic_score,
        experience_score=analysis.experience_score,
        education_score=analysis.education_score,
        score_explanation=analysis.score_explanation,
        matched_skills=analysis.matched_skills or [],
        missing_skills=analysis.missing_skills or [],
        matched_keywords=analysis.matched_keywords or [],
        missing_keywords=analysis.missing_keywords or [],
        improvement_areas=analysis.improvement_areas or [],
        ai_provider=analysis.ai_provider,
        resume_improvements=resume_improvements,
        job_role_recommendations=job_role_recommendations,
        career_roadmap=career_roadmap,
        created_at=analysis.created_at,
    )


def create_job_description(db: Session, user: User, payload: JobDescriptionCreateRequest) -> JobDescription:
    parsed = analyze_job_description(payload.raw_text)
    job = JobDescription(
        user_id=user.id,
        title=payload.title.strip(),
        company=payload.company.strip() if payload.company else None,
        raw_text=payload.raw_text.strip(),
        parsed_data=parsed,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def run_resume_analysis(db: Session, user: User, payload: AnalysisCreateRequest) -> AnalysisDetailResponse:
    resume = (
        db.query(Resume)
        .filter(Resume.id == payload.resume_id, Resume.user_id == user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    if resume.extraction_status == "ocr_required" or not (resume.raw_text or "").strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                resume.extraction_message
                or "This resume does not contain selectable text (OCR required). Please upload a text-based PDF or DOCX."
            ),
        )

    if payload.job_description_id is not None:
        job = (
            db.query(JobDescription)
            .filter(JobDescription.id == payload.job_description_id, JobDescription.user_id == user.id)
            .first()
        )
        if not job:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job description not found.")
    elif payload.job_description_text:
        title = (payload.job_title or "Target Position").strip()
        job = create_job_description(
            db,
            user,
            JobDescriptionCreateRequest(
                title=title,
                company=payload.company,
                raw_text=payload.job_description_text,
            ),
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either an existing job_description_id or job_description_text.",
        )

    parsed_resume = resume.parsed_data or {}
    parsed_jd = job.parsed_data or analyze_job_description(job.raw_text)

    ats_result = evaluate_ats_compatibility(
        resume_text=resume.raw_text or "",
        parsed_resume=parsed_resume,
        jd_text=job.raw_text,
        parsed_jd=parsed_jd,
    )

    improvements, ai_provider = generate_resume_improvements(
        resume_text=resume.raw_text or "",
        parsed_resume=parsed_resume,
        job_title=job.title,
        jd_text=job.raw_text,
        ats_result=ats_result,
        use_claude=payload.use_claude,
    )
    role_recs = recommend_job_roles(parsed_resume=parsed_resume, top_n=5)
    roadmap_recs = generate_career_roadmap(
        parsed_resume=parsed_resume,
        ats_result=ats_result,
        role_recommendations=role_recs,
    )

    analysis = ResumeAnalysis(
        user_id=user.id,
        resume_id=resume.id,
        job_description_id=job.id,
        overall_score=ats_result["overall_score"],
        skills_score=ats_result["skills_score"],
        keyword_score=ats_result["keyword_score"],
        semantic_score=ats_result["semantic_score"],
        experience_score=ats_result["experience_score"],
        education_score=ats_result["education_score"],
        score_explanation=ats_result["score_explanation"],
        matched_skills=ats_result["matched_skills"],
        missing_skills=ats_result["missing_skills"],
        matched_keywords=ats_result["matched_keywords"],
        missing_keywords=ats_result["missing_keywords"],
        improvement_areas=ats_result["improvement_areas"],
        ai_provider=ai_provider,
    )
    db.add(analysis)
    db.flush()

    for rec in improvements + role_recs + roadmap_recs:
        db.add(
            Recommendation(
                analysis_id=analysis.id,
                rec_type=rec["rec_type"],
                category=rec["category"],
                title=rec["title"],
                description=rec["description"],
                priority=rec.get("priority", "medium"),
                metadata_json=rec.get("metadata_json"),
            )
        )

    db.commit()
    db.refresh(analysis)
    return to_analysis_detail(analysis)


def list_user_analyses(db: Session, user: User) -> List[AnalysisSummaryResponse]:
    rows = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .all()
    )
    return [to_analysis_summary(r) for r in rows]


def get_user_analysis(db: Session, user: User, analysis_id: int) -> AnalysisDetailResponse:
    analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.id == analysis_id, ResumeAnalysis.user_id == user.id)
        .first()
    )
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis record not found.")
    return to_analysis_detail(analysis)


def compare_user_analyses(db: Session, user: User, ids: List[int]) -> AnalysisCompareResponse:
    if len(ids) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Select at least 2 analyses to compare.",
        )
    rows = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == user.id, ResumeAnalysis.id.in_(ids))
        .order_by(ResumeAnalysis.created_at.asc())
        .all()
    )
    if len(rows) < 2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Could not find at least 2 matching analyses for your account.",
        )

    details = [to_analysis_detail(r) for r in rows]
    first, latest = details[0], details[-1]
    score_delta = round(latest.overall_score - first.overall_score, 1)

    first_matched = set(first.matched_skills)
    latest_matched = set(latest.matched_skills)
    newly_matched = sorted(latest_matched - first_matched)

    missing_sets = [set(d.missing_skills) for d in details]
    persistent_missing = sorted(set.intersection(*missing_sets)) if missing_sets else []

    return AnalysisCompareResponse(
        analyses=details,
        score_delta=score_delta,
        newly_matched_skills=newly_matched,
        persistent_missing_skills=persistent_missing,
    )


def delete_user_analysis(db: Session, user: User, analysis_id: int) -> None:
    analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.id == analysis_id, ResumeAnalysis.user_id == user.id)
        .first()
    )
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis record not found.")
    db.delete(analysis)
    db.commit()
