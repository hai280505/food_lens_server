"""
AI Model Log schemas.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AIModelLogCreate(BaseModel):
    """Body to create an AI model log linked to a scan."""
    scan_id: str
    model_version: str
    top_predictions: Optional[list[dict]] = None
    inference_time_ms: Optional[float] = None


class AIModelLogResponse(BaseModel):
    """AI model prediction log."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    model_version: str
    top_predictions: Optional[list[dict]] = None
    inference_time_ms: Optional[float] = None
    created_at: datetime
