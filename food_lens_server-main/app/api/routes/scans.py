"""
Scan routes — create and retrieve food scan history (protected).
"""

from datetime import date as date_type
from typing import Optional

import os
import shutil

from fastapi import (
    APIRouter,
    Depends,
    Query,
    UploadFile,
    File,
    Form,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.crud import crud_scan
from app.models.user import User
from app.schemas.scan import (
    ScanCreate,
    ScanResponse,
    ScanDetailResponse,
)
from app.services.scan_service import (
    create_scan_with_nutrition_update,
)
from app.services.ai_scan_service import (
    analyze_food_image,
)
from app.utils.exceptions import not_found


router = APIRouter()

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post(
    "/ai",
    summary="AI food recognition scan",
)
async def ai_scan(
    portion_grams: float = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload food image and let AI predict food automatically.
    """

    # save uploaded image
    image_path = f"{UPLOAD_DIR}/{file.filename}"

    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # analyze image with AI
    result = await analyze_food_image(
        db=db,
        user_id=current_user.id,
        image_path=image_path,
        portion_grams=portion_grams,
    )

    return result


@router.post(
    "/",
    response_model=ScanResponse,
    status_code=201,
    summary="Create a food scan record",
)
async def create_scan(
    body: ScanCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a scan record:
    - Calculates total_calories = (portion_grams / 100) * food.calories_per_100g
    - Auto-updates daily_nutrition_log for the eaten_date
    - Optionally saves AI model predictions
    """

    scan = await create_scan_with_nutrition_update(
        db,
        current_user.id,
        body,
    )

    return ScanResponse.model_validate(scan)


@router.get(
    "/",
    response_model=list[ScanResponse],
    summary="Get user's scan history",
)
async def list_scans(
    eaten_date: Optional[date_type] = Query(
        None,
        description="Filter by date",
    ),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List scan history for the authenticated user.
    Optionally filter by eaten_date.
    """

    if eaten_date:
        scans = await crud_scan.get_scans_by_user_and_date(
            db,
            current_user.id,
            eaten_date,
        )
    else:
        scans = await crud_scan.get_scans_by_user(
            db,
            current_user.id,
            skip=skip,
            limit=limit,
        )

    return [
        ScanResponse.model_validate(s)
        for s in scans
    ]


@router.get(
    "/{scan_id}",
    response_model=ScanDetailResponse,
    summary="Get detailed scan info (from view)",
)
async def get_scan_detail(
    scan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get enriched scan details by querying v_scan_details view.
    Includes food name, category, and AI model info.
    """

    detail = await crud_scan.get_scan_details_view(
        db,
        scan_id,
        current_user.id,
    )

    if detail is None:
        not_found(f"Scan '{scan_id}' not found")

    return ScanDetailResponse(**detail)