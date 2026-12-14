"""Resume analysis and recommendation schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AnalysisCreateRequest(BaseModel):
    resume_id: int
    job_description_id: Optional[int] = None
    job_title: Optional[str] = Field(None, min_length=2, max_length=200)
    company: Optional[str] = Field(None, max_length=150)
    job_description_text: Optional[str] = Field(None, min_length=30, max_length=40000)
    use_claude: bool = False


class RecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rec_type: str
    category: str
    title: str
    description: str
    priority: str
    metadata_json: Optional[Dict[str, Any]] = None


class AnalysisSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resume_id: int
    resume_filename: str
    job_description_id: int
    job_title: str
    company: Optional[str] = None
    overall_score: float
    skills_score: float
    keyword_score: float
    semantic_score: float
    experience_score: float
    education_score: float
    matched_skills_count: int
    missing_skills_count: int
    ai_provider: str
    created_at: datetime


class AnalysisDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resume_id: int
    resume_filename: str
    job_description_id: int
    job_title: str
    company: Optional[str] = None
    job_parsed_data: Dict[str, Any] = {}
    resume_skills_by_category: Dict[str, List[str]] = {}
    overall_score: float
    skills_score: float
    keyword_score: float
    semantic_score: float
    experience_score: float
    education_score: float
    score_explanation: str
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    matched_keywords: List[str] = []
    missing_keywords: List[str] = []
    improvement_areas: List[str] = []
    ai_provider: str
    resume_improvements: List[RecommendationResponse] = []
    job_role_recommendations: List[RecommendationResponse] = []
    career_roadmap: List[RecommendationResponse] = []
    created_at: datetime


class AnalysisCompareResponse(BaseModel):
    analyses: List[AnalysisDetailResponse]
    score_delta: Optional[float] = None
    newly_matched_skills: List[str] = []
    persistent_missing_skills: List[str] = []
