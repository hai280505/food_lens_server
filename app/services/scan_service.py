"""
Scan service — business logic for creating scans and updating nutrition.

Core formula:
    total_calories = (portion_grams / 100) * food.calories_per_100g
    (same proportional logic for protein, carbs, fat)
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.scan_history import ScanHistory
from app.models.food import Food
from app.crud import crud_scan, crud_food, crud_nutrition, crud_ai_model
from app.crud.crud_user import get_profile_by_user_id
from app.schemas.scan import ScanCreate
from app.utils.exceptions import not_found, bad_request


async def create_scan_with_nutrition_update(
    db: AsyncSession,
    user_id: str,
    data: ScanCreate,
) -> ScanHistory:
    """
    Full scan creation workflow:
      1. Validate food exists
      2. Calculate total_calories and macros
      3. Insert scan_history
      4. Auto-update daily_nutrition_log (create or add)
      5. Optionally create ai_model_log
      6. Commit transaction
    """

    # ── 1. Validate food ──────────────────────────────────────────────────
    food: Food | None = await crud_food.get_food_by_id(db, data.food_id)
    if food is None:
        not_found(f"Food with id '{data.food_id}' not found")

    # ── 2. Calculate nutrition based on portion ───────────────────────────
    ratio = data.portion_grams / 100.0
    total_calories = round(ratio * food.calories_per_100g, 2)
    total_protein  = round(ratio * food.protein_g, 2)
    total_carbs    = round(ratio * food.carbs_g, 2)
    total_fat      = round(ratio * food.fat_g, 2)

    # ── 3. Create scan record ─────────────────────────────────────────────
    scan = await crud_scan.create_scan(
        db,
        user_id=user_id,
        food_id=data.food_id,
        image_url=data.image_url,
        portion_grams=data.portion_grams,
        total_calories=total_calories,
        confidence_score=data.confidence_score,
        meal_type=data.meal_type,
        eaten_date=data.eaten_date,
        eaten_time=data.eaten_time,
    )

    # ── 4. Update daily nutrition log ─────────────────────────────────────
    # Determine calorie goal from user profile (TDEE), if available
    calorie_goal = None
    profile = await get_profile_by_user_id(db, user_id)
    if profile and profile.tdee_calories:
        calorie_goal = profile.tdee_calories

    await crud_nutrition.add_nutrition_to_daily_log(
        db,
        user_id=user_id,
        log_date=data.eaten_date,
        calories=total_calories,
        protein_g=total_protein,
        carbs_g=total_carbs,
        fat_g=total_fat,
        calorie_goal=calorie_goal,
    )

    # ── 5. Create AI model log (optional) ─────────────────────────────────
    if data.ai_model_version:
        await crud_ai_model.create_ai_log(
            db,
            scan_id=scan.id,
            model_version=data.ai_model_version,
            top_predictions=data.ai_top_predictions,
            inference_time_ms=data.ai_inference_time_ms,
        )

    # ── 6. Commit everything in one transaction ───────────────────────────
    await db.commit()
    await db.refresh(scan)
    return scan
