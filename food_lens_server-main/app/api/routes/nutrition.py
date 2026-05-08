"""
Nutrition routes — daily logs, summaries, recommendations (protected).
"""

from datetime import date as date_type

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.crud import crud_nutrition
from app.models.user import User
from app.schemas.nutrition import (
    DailyNutritionResponse,
    DailySummaryResponse,
    NutritionRecommendationResponse,
)
from app.services.nutrition_service import get_daily_nutrition_with_progress
from app.utils.exceptions import not_found

router = APIRouter()


@router.get(
    "/daily",
    response_model=DailyNutritionResponse,
    summary="Get daily nutrition with calorie progress",
)
async def get_daily_nutrition(
    log_date: date_type = Query(..., description="Date in YYYY-MM-DD format"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get the daily nutrition log for a specific date.
    Includes calorie_progress_pct = (total_calories / calorie_goal) * 100.
    """
    result = await get_daily_nutrition_with_progress(db, current_user.id, log_date)
    if result is None:
        not_found(f"No nutrition log found for {log_date}")
    return result


@router.get(
    "/daily/summary",
    response_model=DailySummaryResponse,
    summary="Get daily summary from view",
)
async def get_daily_summary(
    log_date: date_type = Query(..., description="Date in YYYY-MM-DD format"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Query v_daily_summary view for the user + date.
    Returns user name, totals, calorie goal, and calorie percentage.
    """
    summary = await crud_nutrition.get_daily_summary_view(
        db, current_user.id, log_date
    )
    if summary is None:
        not_found(f"No daily summary found for {log_date}")
    return DailySummaryResponse(**summary)


@router.get(
    "/recommendations",
    response_model=list[NutritionRecommendationResponse],
    summary="Get active nutrition recommendations",
)
async def get_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all active nutrition recommendations for the user."""
    recs = await crud_nutrition.get_active_recommendations(db, current_user.id)
    return [NutritionRecommendationResponse.model_validate(r) for r in recs]
