"""
Base module — imports ALL models so Alembic auto-detect picks them up.
Import this module (not base_class) in alembic/env.py.
"""

from app.db.base_class import Base                                       # noqa: F401

# ── Import every model so its table is registered on Base.metadata ────
from app.models.user import User                                         # noqa: F401
from app.models.user_profile import UserProfile                          # noqa: F401
from app.models.food_category import FoodCategory                        # noqa: F401
from app.models.food import Food                                         # noqa: F401
from app.models.scan_history import ScanHistory                          # noqa: F401
from app.models.daily_nutrition_log import DailyNutritionLog             # noqa: F401
from app.models.nutrition_recommendation import NutritionRecommendation  # noqa: F401
from app.models.ai_model_log import AIModelLog                           # noqa: F401
