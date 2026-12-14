"""Resume upload and parsed resume schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class ExtractedSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_name: str
    category: str
    confidence: float
    source: str


class ResumeSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    extraction_status: str
    extraction_message: Optional[str] = None
    page_count: int
    word_count: int
    created_at: datetime
    skill_count: int = 0


class ResumeDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    extraction_status: str
    extraction_message: Optional[str] = None
    page_count: int
    word_count: int
    raw_text: Optional[str] = None
    parsed_data: Dict[str, Any] = {}
    skills_by_category: Dict[str, List[str]] = {}
    skills: List[ExtractedSkillResponse] = []
    created_at: datetime
