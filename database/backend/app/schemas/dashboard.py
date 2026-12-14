"""Dashboard analytics schemas."""

from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel

from app.schemas.analysis import AnalysisSummaryResponse, RecommendationResponse


class ScoreTrendPoint(BaseModel):
    analysis_id: int
    label: str
    date: str
    overall_score: float
    skills_score: float
    semantic_score: float


class DashboardResponse(BaseModel):
    total_resumes: int
    total_analyses: int
    average_score: float
    highest_score: float
    detected_skills: Dict[str, List[str]]
    top_missing_skills: List[Dict[str, int | str]]
    recent_analyses: List[AnalysisSummaryResponse]
    score_trend: List[ScoreTrendPoint]
    recommended_roles: List[RecommendationResponse]
    top_improvements: List[RecommendationResponse]
    career_roadmap: List[RecommendationResponse]
