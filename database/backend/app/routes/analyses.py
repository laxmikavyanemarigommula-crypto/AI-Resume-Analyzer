"""ATS compatibility analysis, history, comparison, and report export API routes."""

from __future__ import annotations

import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.analysis import (
    AnalysisCompareResponse,
    AnalysisCreateRequest,
    AnalysisDetailResponse,
    AnalysisSummaryResponse,
)
from app.services.analysis_service import (
    compare_user_analyses,
    delete_user_analysis,
    get_user_analysis,
    list_user_analyses,
    run_resume_analysis,
)
from app.utils.report_generator import generate_analysis_pdf
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/analyses", tags=["Analyses"])


@router.post("", response_model=AnalysisDetailResponse, status_code=status.HTTP_201_CREATED)
def create_analysis(
    payload: AnalysisCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return run_resume_analysis(db, current_user, payload)


@router.get("", response_model=List[AnalysisSummaryResponse])
def list_analyses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_user_analyses(db, current_user)


@router.get("/compare", response_model=AnalysisCompareResponse)
def compare_analyses(
    ids: str = Query(..., description="Comma-separated analysis IDs, e.g. 1,2"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        parsed_ids = [int(part.strip()) for part in ids.split(",") if part.strip()]
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Analysis IDs must be comma-separated integers.",
        ) from exc
    return compare_user_analyses(db, current_user, parsed_ids)


@router.get("/{analysis_id}", response_model=AnalysisDetailResponse)
def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_analysis(db, current_user, analysis_id)


@router.get("/{analysis_id}/report")
def download_analysis_report(
    analysis_id: int,
    format: str = Query("pdf", pattern="^(pdf|json)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    detail = get_user_analysis(db, current_user, analysis_id)
    payload_dict = detail.model_dump(mode="json")

    if format == "json":
        json_bytes = json.dumps(payload_dict, indent=2).encode("utf-8")
        return Response(
            content=json_bytes,
            media_type="application/json",
            headers={
                "Content-Disposition": f'attachment; filename="resume_analysis_{analysis_id}.json"'
            },
        )

    pdf_bytes = generate_analysis_pdf(payload_dict)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="resume_analysis_{analysis_id}.pdf"'
        },
    )


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_user_analysis(db, current_user, analysis_id)
