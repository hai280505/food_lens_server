"""
Food routes — list, filter, and search foods (public).
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.crud import crud_food
from app.schemas.food import FoodResponse, FoodCategoryResponse, FoodWithCategory
from app.utils.exceptions import not_found

router = APIRouter()


@router.get(
    "/",
    response_model=list[FoodResponse],
    summary="Get all foods (paginated)",
)
async def list_foods(
    category_id: Optional[str] = Query(None, description="Filter by category ID"),
    search: Optional[str] = Query(None, description="Search by food name"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """
    Return foods with optional filtering:
    - **category_id**: filter by food category
    - **search**: search by name (EN or VI)
    - Supports pagination via skip/limit
    """
    if search:
        foods = await crud_food.search_foods_by_name(db, search, skip=skip, limit=limit)
    elif category_id:
        foods = await crud_food.get_foods_by_category(db, category_id, skip=skip, limit=limit)
    else:
        foods = await crud_food.get_all_foods(db, skip=skip, limit=limit)

    return [FoodResponse.model_validate(f) for f in foods]


@router.get(
    "/categories",
    response_model=list[FoodCategoryResponse],
    summary="Get all food categories",
)
async def list_categories(db: AsyncSession = Depends(get_db)):
    """Return all food categories."""
    categories = await crud_food.get_all_categories(db)
    return [FoodCategoryResponse.model_validate(c) for c in categories]


@router.get(
    "/{food_id}",
    response_model=FoodWithCategory,
    summary="Get a single food by ID",
)
async def get_food(food_id: str, db: AsyncSession = Depends(get_db)):
    """Fetch a food item with its category details."""
    food = await crud_food.get_food_by_id(db, food_id)
    if food is None:
        not_found(f"Food '{food_id}' not found")
    return FoodWithCategory.model_validate(food)
