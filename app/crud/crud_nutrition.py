"""
CRUD operations for daily_nutrition_log and nutrition_recommendations.
"""

import uuid
from datetime import date as date_type
from typing import Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_nutrition_log import DailyNutritionLog
from app.models.nutrition_recommendation import NutritionRecommendation


# ── Daily Nutrition Log ───────────────────────────────────────────────────────

async def get_daily_log(
    db: AsyncSession,
    user_id: str,
    log_date: date_type,
) -> Optional[DailyNutritionLog]:
    """Get the nutrition log for a user on a specific date."""
    result = await db.execute(
        select(DailyNutritionLog).where(
            DailyNutritionLog.user_id == user_id,
            DailyNutritionLog.log_date == log_date,
        )
    )
    return result.scalar_one_or_none()


async def get_or_create_daily_log(
    db: AsyncSession,
    user_id: str,
    log_date: date_type,
    calorie_goal: Optional[float] = None,
) -> DailyNutritionLog:
    """Return existing daily log or create a fresh one."""
    log = await get_daily_log(db, user_id, log_date)
    if log is not None:
        return log

    log = DailyNutritionLog(
        id=str(uuid.uuid4()),
        user_id=user_id,
        log_date=log_date,
        total_calories=0,
        total_protein_g=0,
        total_carbs_g=0,
        total_fat_g=0,
        calorie_goal=calorie_goal,
    )
    db.add(log)
    await db.flush()
    await db.refresh(log)
    return log


async def add_nutrition_to_daily_log(
    db: AsyncSession,
    user_id: str,
    log_date: date_type,
    calories: float,
    protein_g: float,
    carbs_g: float,
    fat_g: float,
    calorie_goal: Optional[float] = None,
) -> DailyNutritionLog:
    """
    Add nutrition values to the daily log.
    Creates record if it doesn't exist; updates totals if it does.
    """
    log = await get_or_create_daily_log(db, user_id, log_date, calorie_goal)
    log.total_calories += calories
    log.total_protein_g += protein_g
    log.total_carbs_g += carbs_g
    log.total_fat_g += fat_g

    if calorie_goal is not None:
        log.calorie_goal = calorie_goal

    await db.flush()
    await db.refresh(log)
    return log


# ── Daily Summary (from view) ────────────────────────────────────────────────

async def get_daily_summary_view(
    db: AsyncSession,
    user_id: str,
    log_date: date_type,
) -> Optional[dict]:
    """Query v_daily_summary view."""
    result = await db.execute(
        text(
            "SELECT * FROM v_daily_summary "
            "WHERE user_id = :user_id AND log_date = :log_date"
        ),
        {"user_id": user_id, "log_date": log_date},
    )
    row = result.mappings().first()
    return dict(row) if row else None


# ── Nutrition Recommendations ─────────────────────────────────────────────────

async def get_active_recommendations(
    db: AsyncSession, user_id: str
) -> list[NutritionRecommendation]:
    """Get all active recommendations for a user."""
    result = await db.execute(
        select(NutritionRecommendation).where(
            NutritionRecommendation.user_id == user_id,
            NutritionRecommendation.is_active == True,  # noqa: E712
        ).order_by(NutritionRecommendation.created_at.desc())
    )
    return list(result.scalars().all())
