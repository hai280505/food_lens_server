"""
User & profile schemas — responses and update payloads.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UserResponse(BaseModel):
    """Public-facing user representation."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: str
    email: str
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class UserProfileResponse(BaseModel):
    """User profile data."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    activity_level: Optional[str] = None
    tdee_calories: Optional[float] = None
    goal: Optional[str] = None
    updated_at: datetime


class UserProfileUpdate(BaseModel):
    """Body for PUT /users/me/profile."""
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    age: Optional[int] = Field(None, ge=1, le=150)
    gender: Optional[str] = None
    activity_level: Optional[str] = None
    tdee_calories: Optional[float] = None
    goal: Optional[str] = None


class UserWithProfile(BaseModel):
    """Combined user + profile for convenience."""
    model_config = ConfigDict(from_attributes=True)

    user: UserResponse
    profile: Optional[UserProfileResponse] = None
