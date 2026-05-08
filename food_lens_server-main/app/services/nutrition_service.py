"""
Nutrition service — business logic for daily nutrition summaries.
"""

from datetime import date as date_type
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import crud_nutrition
from app.schemas.nutrition import DailyNutritionResponse


async def get_daily_nutrition_with_progress(
    db: AsyncSession,
    user_id: str,
    log_date: date_type,
) -> Optional[DailyNutritionResponse]:
    """
    Get daily nutrition log and compute calorie progress percentage.
    Formula: calorie_progress_pct = (total_calories / calorie_goal) * 100
    """
    log = await crud_nutrition.get_daily_log(db, user_id, log_date)
    if log is None:
        return None

    progress_pct = None
    if log.calorie_goal and log.calorie_goal > 0:
        progress_pct = round((log.total_calories / log.calorie_goal) * 100, 1)

    return DailyNutritionResponse(
        id=log.id,
        user_id=log.user_id,
        log_date=log.log_date,
        total_calories=log.total_calories,
        total_protein_g=log.total_protein_g,
        total_carbs_g=log.total_carbs_g,
        total_fat_g=log.total_fat_g,
        calorie_goal=log.calorie_goal,
        calorie_progress_pct=progress_pct,
        updated_at=log.updated_at,
    )
