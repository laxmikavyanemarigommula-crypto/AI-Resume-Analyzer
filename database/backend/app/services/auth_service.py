"""Authentication and user profile management service."""

from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import (
    PasswordChangeRequest,
    TokenResponse,
    UserLoginRequest,
    UserProfileUpdateRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.utils.security import create_access_token, hash_password, verify_password


def register_user(db: Session, payload: UserRegisterRequest) -> TokenResponse:
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
        headline=payload.headline.strip() if payload.headline else None,
        target_role=payload.target_role.strip() if payload.target_role else None,
        experience_level=payload.experience_level.strip() if payload.experience_level else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


def authenticate_user(db: Session, payload: UserLoginRequest) -> TokenResponse:
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive.",
        )

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


def update_user_profile(db: Session, user: User, payload: UserProfileUpdateRequest) -> UserResponse:
    for field in ("full_name", "headline", "target_role", "experience_level", "location", "bio"):
        val = getattr(payload, field)
        if val is not None:
            setattr(user, field, val.strip() if isinstance(val, str) else val)

    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def change_user_password(db: Session, user: User, payload: PasswordChangeRequest) -> None:
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    user.password_hash = hash_password(payload.new_password)
    db.add(user)
    db.commit()
