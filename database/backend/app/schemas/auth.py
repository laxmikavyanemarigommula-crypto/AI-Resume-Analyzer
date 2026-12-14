"""Authentication and user profile schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    headline: Optional[str] = Field(None, max_length=200)
    target_role: Optional[str] = Field(None, max_length=120)
    experience_level: Optional[str] = Field(None, max_length=60)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=150)
    headline: Optional[str] = Field(None, max_length=200)
    target_role: Optional[str] = Field(None, max_length=120)
    experience_level: Optional[str] = Field(None, max_length=60)
    location: Optional[str] = Field(None, max_length=120)
    bio: Optional[str] = Field(None, max_length=2000)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    headline: Optional[str] = None
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
