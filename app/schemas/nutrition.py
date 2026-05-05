"""
Nutrition schemas — daily log, summary, and recommendations.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DailyNutritionResponse(BaseModel):
    """Daily nutrition log entry."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    log_date: date
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    calorie_goal: Optional[float] = None
    calorie_progress_pct: Optional[float] = None
    updated_at: datetime


class DailySummaryResponse(BaseModel):
    """Data from v_daily_summary view."""
    user_id: str
    full_name: str
    log_date: date
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    calorie_goal: Optional[float] = None
    calorie_pct: Optional[float] = None


class NutritionRecommendationResponse(BaseModel):
    """Nutrition recommendation for a user."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    description: Optional[str] = None
    recommendation_type: str
    target_calories: Optional[float] = None
    is_active: bool
    created_at: datetime
