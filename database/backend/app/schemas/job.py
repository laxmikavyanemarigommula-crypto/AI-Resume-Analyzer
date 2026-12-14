"""Job description schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class JobDescriptionCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    company: Optional[str] = Field(None, max_length=150)
    raw_text: str = Field(..., min_length=30, max_length=40000)


class JobDescriptionParsed(BaseModel):
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    qualifications: List[str] = []
    experience_requirements: List[str] = []
    min_years_experience: Optional[int] = None
    responsibilities: List[str] = []
    keywords: List[str] = []


class JobDescriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company: Optional[str] = None
    raw_text: str
    parsed_data: Dict[str, Any] = {}
    created_at: datetime
