"""
CRUD operations for ai_model_logs.
"""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_model_log import AIModelLog


async def create_ai_log(
    db: AsyncSession,
    *,
    scan_id: str,
    model_version: str,
    top_predictions: Optional[list[dict]] = None,
    inference_time_ms: Optional[float] = None,
) -> AIModelLog:
    """Create an AI model prediction log linked to a scan."""
    log = AIModelLog(
        id=str(uuid.uuid4()),
        scan_id=scan_id,
        model_version=model_version,
        top_predictions=top_predictions,
        inference_time_ms=inference_time_ms,
    )
    db.add(log)
    await db.flush()
    await db.refresh(log)
    return log


async def get_by_scan_id(
    db: AsyncSession, scan_id: str
) -> Optional[AIModelLog]:
    """Fetch the AI log for a given scan."""
    result = await db.execute(
        select(AIModelLog).where(AIModelLog.scan_id == scan_id)
    )
    return result.scalar_one_or_none()
