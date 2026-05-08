"""
CRUD operations for scan_history.
"""

import uuid
from datetime import date as date_type
from typing import Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.scan_history import ScanHistory


async def create_scan(
    db: AsyncSession,
    *,
    user_id: str,
    food_id: str,
    image_url: Optional[str],
    portion_grams: float,
    total_calories: float,
    confidence_score: Optional[float],
    meal_type: str,
    eaten_date: date_type,
    eaten_time=None,
) -> ScanHistory:
    """Insert a new scan_history record."""
    scan = ScanHistory(
        id=str(uuid.uuid4()),
        user_id=user_id,
        food_id=food_id,
        image_url=image_url,
        portion_grams=portion_grams,
        total_calories=total_calories,
        confidence_score=confidence_score,
        meal_type=meal_type,
        eaten_date=eaten_date,
        eaten_time=eaten_time,
    )
    db.add(scan)
    await db.flush()           # flush to get the ID without committing
    await db.refresh(scan)
    return scan


async def get_scan_by_id(
    db: AsyncSession, scan_id: str
) -> Optional[ScanHistory]:
    """Get a single scan by ID with food eager-loaded."""
    result = await db.execute(
        select(ScanHistory)
        .options(selectinload(ScanHistory.food), selectinload(ScanHistory.ai_model_log))
        .where(ScanHistory.id == scan_id)
    )
    return result.scalar_one_or_none()


async def get_scans_by_user(
    db: AsyncSession,
    user_id: str,
    *,
    skip: int = 0,
    limit: int = 50,
) -> list[ScanHistory]:
    """Get all scans for a user, newest first."""
    result = await db.execute(
        select(ScanHistory)
        .where(ScanHistory.user_id == user_id)
        .order_by(ScanHistory.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_scans_by_user_and_date(
    db: AsyncSession,
    user_id: str,
    eaten_date: date_type,
) -> list[ScanHistory]:
    """Get scans for a user on a specific date."""
    result = await db.execute(
        select(ScanHistory)
        .where(
            ScanHistory.user_id == user_id,
            ScanHistory.eaten_date == eaten_date,
        )
        .order_by(ScanHistory.eaten_time)
    )
    return list(result.scalars().all())


async def get_scan_details_view(
    db: AsyncSession, scan_id: str, user_id: str
) -> Optional[dict]:
    """Query the v_scan_details view for a specific scan."""
    result = await db.execute(
        text(
            "SELECT * FROM v_scan_details WHERE scan_id = :scan_id AND user_id = :user_id"
        ),
        {"scan_id": scan_id, "user_id": user_id},
    )
    row = result.mappings().first()
    return dict(row) if row else None
