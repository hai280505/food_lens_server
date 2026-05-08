"""
Scan history schemas — create and response models.
"""

from datetime import date, time, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ScanCreate(BaseModel):
    """Body for POST /scans/ — create a new food scan."""
    food_id: str
    image_url: Optional[str] = None
    portion_grams: float = Field(100.0, gt=0)
    confidence_score: Optional[float] = Field(None, ge=0, le=1)
    meal_type: str = "other"
    eaten_date: date
    eaten_time: Optional[time] = None

    # Optional AI model data (will create ai_model_logs entry)
    ai_model_version: Optional[str] = None
    ai_top_predictions: Optional[list[dict]] = None
    ai_inference_time_ms: Optional[float] = None


class ScanResponse(BaseModel):
    """Scan record returned from the API."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    food_id: str
    image_url: Optional[str] = None
    portion_grams: float
    total_calories: float
    confidence_score: Optional[float] = None
    meal_type: str
    eaten_date: date
    eaten_time: Optional[time] = None
    created_at: datetime


class ScanDetailResponse(BaseModel):
    """Enriched scan details from v_scan_details view."""
    scan_id: str
    user_id: str
    eaten_date: date
    eaten_time: Optional[time] = None
    meal_type: str
    portion_grams: float
    total_calories: float
    confidence_score: Optional[float] = None
    food_name: str
    food_name_vi: Optional[str] = None
    category_name: str
    category_name_vi: Optional[str] = None
    model_version: Optional[str] = None
    inference_time_ms: Optional[float] = None
