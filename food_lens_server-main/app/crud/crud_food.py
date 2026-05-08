"""
CRUD operations for foods and food categories.
"""

from typing import Optional

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.food import Food
from app.models.food_category import FoodCategory


# ── Category CRUD ─────────────────────────────────────────────────────────────

async def get_all_categories(db: AsyncSession) -> list[FoodCategory]:
    """Return all food categories."""
    result = await db.execute(select(FoodCategory).order_by(FoodCategory.name))
    return list(result.scalars().all())


async def get_category_by_id(
    db: AsyncSession, category_id: str
) -> Optional[FoodCategory]:
    """Fetch a single category by ID."""
    result = await db.execute(
        select(FoodCategory).where(FoodCategory.id == category_id)
    )
    return result.scalar_one_or_none()


# ── Food CRUD ─────────────────────────────────────────────────────────────────

async def get_all_foods(
    db: AsyncSession,
    *,
    skip: int = 0,
    limit: int = 100,
) -> list[Food]:
    """Return paginated list of all foods."""
    result = await db.execute(
        select(Food)
        .options(selectinload(Food.category))
        .order_by(Food.name)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_food_by_id(db: AsyncSession, food_id: str) -> Optional[Food]:
    """Fetch a single food by ID with category eager-loaded."""
    result = await db.execute(
        select(Food)
        .options(selectinload(Food.category))
        .where(Food.id == food_id)
    )
    return result.scalar_one_or_none()


async def get_food_by_name(
    db: AsyncSession,
    name: str
) -> Optional[Food]:
    """Fetch a single food by exact name."""
    result = await db.execute(
        select(Food)
        .options(selectinload(Food.category))
        .where(Food.name == name)
    )
    return result.scalar_one_or_none()


async def get_foods_by_category(
    db: AsyncSession,
    category_id: str,
    *,
    skip: int = 0,
    limit: int = 100,
) -> list[Food]:
    """Filter foods by category ID."""
    result = await db.execute(
        select(Food)
        .options(selectinload(Food.category))
        .where(Food.category_id == category_id)
        .order_by(Food.name)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def search_foods_by_name(
    db: AsyncSession,
    query: str,
    *,
    skip: int = 0,
    limit: int = 100,
) -> list[Food]:
    """Search foods by name (English or Vietnamese) using LIKE."""
    pattern = f"%{query}%"
    result = await db.execute(
        select(Food)
        .options(selectinload(Food.category))
        .where(
            or_(
                Food.name.ilike(pattern),
                Food.name_vi.ilike(pattern),
            )
        )
        .order_by(Food.name)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())