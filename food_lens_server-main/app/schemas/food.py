"""
Food & category schemas.
"""

from typing import Optional

from pydantic import BaseModel, ConfigDict


class FoodCategoryResponse(BaseModel):
    """Food category representation."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    name_vi: str
    icon_url: Optional[str] = None


class FoodResponse(BaseModel):
    """Full food item with nutritional data."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    category_id: str
    name: str
    name_vi: Optional[str] = None
    calories_per_100g: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sodium_mg: float
    image_url: Optional[str] = None
    is_vietnamese: bool


class FoodWithCategory(BaseModel):
    """Food item including its category details."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    name_vi: Optional[str] = None
    calories_per_100g: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sodium_mg: float
    image_url: Optional[str] = None
    is_vietnamese: bool
    category: FoodCategoryResponse
