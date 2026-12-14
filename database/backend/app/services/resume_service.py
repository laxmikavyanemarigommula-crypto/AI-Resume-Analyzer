"""Resume upload, extraction, parsing, and persistence service."""

from __future__ import annotations

from typing import Dict, List

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.extracted_skill import ExtractedSkill
from app.models.resume import Resume
from app.models.user import User
from app.nlp.resume_parser import parse_resume
from app.nlp.skill_taxonomy import CATEGORY_LABELS
from app.nlp.text_extractor import extract_resume_text
from app.schemas.resume import (
    ExtractedSkillResponse,
    ResumeDetailResponse,
    ResumeSummaryResponse,
)
from app.utils.file_handler import delete_stored_file, validate_and_save_upload


def _group_skills(skills: List[ExtractedSkill]) -> Dict[str, List[str]]:
    grouped: Dict[str, List[str]] = {cat: [] for cat in CATEGORY_LABELS}
    for skill in skills:
        grouped.setdefault(skill.category, []).append(skill.skill_name)
    return {cat: sorted(vals) for cat, vals in grouped.items() if vals}


def _to_detail_response(resume: Resume) -> ResumeDetailResponse:
    return ResumeDetailResponse(
        id=resume.id,
        original_filename=resume.original_filename,
        file_type=resume.file_type,
        file_size_bytes=resume.file_size_bytes,
        extraction_status=resume.extraction_status,
        extraction_message=resume.extraction_message,
        page_count=resume.page_count,
        word_count=resume.word_count,
        raw_text=resume.raw_text,
        parsed_data=resume.parsed_data or {},
        skills_by_category=_group_skills(resume.skills),
        skills=[ExtractedSkillResponse.model_validate(s) for s in resume.skills],
        created_at=resume.created_at,
    )


async def upload_and_parse_resume(db: Session, user: User, file: UploadFile) -> ResumeDetailResponse:
    (
        original_filename,
        stored_filename,
        file_type,
        file_size_bytes,
        file_hash,
        saved_path,
    ) = await validate_and_save_upload(file, user.id)

    try:
        extraction = extract_resume_text(saved_path, file_type)
        parsed = parse_resume(extraction.raw_text)

        resume = Resume(
            user_id=user.id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_type=file_type,
            file_size_bytes=file_size_bytes,
            file_hash=file_hash,
            raw_text=extraction.raw_text,
            extraction_status=extraction.status,
            extraction_message=extraction.message,
            page_count=extraction.page_count,
            word_count=extraction.word_count,
            parsed_data=parsed,
        )
        db.add(resume)
        db.flush()

        all_skills_cat = parsed.get("all_skills_by_category") or {}
        for category, skill_names in all_skills_cat.items():
            for skill_name in skill_names:
                db.add(
                    ExtractedSkill(
                        resume_id=resume.id,
                        skill_name=skill_name,
                        category=category,
                        confidence=1.0,
                        source="nlp",
                    )
                )

        db.commit()
        db.refresh(resume)
        return _to_detail_response(resume)
    except Exception:
        db.rollback()
        delete_stored_file(stored_filename)
        raise


def list_user_resumes(db: Session, user: User) -> List[ResumeSummaryResponse]:
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    return [
        ResumeSummaryResponse(
            id=r.id,
            original_filename=r.original_filename,
            file_type=r.file_type,
            file_size_bytes=r.file_size_bytes,
            extraction_status=r.extraction_status,
            extraction_message=r.extraction_message,
            page_count=r.page_count,
            word_count=r.word_count,
            created_at=r.created_at,
            skill_count=len(r.skills),
        )
        for r in resumes
    ]


def get_user_resume(db: Session, user: User, resume_id: int) -> ResumeDetailResponse:
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )
    return _to_detail_response(resume)


def delete_user_resume(db: Session, user: User, resume_id: int) -> None:
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )
    stored = resume.stored_filename
    db.delete(resume)
    db.commit()
    delete_stored_file(stored)
