from app.ml.predictor import predict_food

from app.crud import crud_food

from app.schemas.scan import ScanCreate

from datetime import date

from app.services.scan_service import (
    create_scan_with_nutrition_update
)

async def analyze_food_image(
    db,
    user_id,
    image_path,
    portion_grams,
):

    # AI predict
    result = predict_food(image_path)

    food_name = result["food_name"]

    confidence = result["confidence"]

    # tìm food trong DB
    food = await crud_food.get_food_by_name(
        db,
        food_name
    )

    if not food:
        raise Exception(
            f"Food '{food_name}' not found in DB"
        )

    # tạo scan data
    scan_data = ScanCreate(
        food_id=food.id,
        image_url=image_path,
        portion_grams=portion_grams,
        confidence_score=confidence,
        eaten_date=date.today(),
    )

    # dùng logic cũ
    return await create_scan_with_nutrition_update(
        db,
        user_id,
        scan_data
    )