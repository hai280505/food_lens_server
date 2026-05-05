"""
AIModelLog model — maps to the `ai_model_logs` table.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, Float, JSON, TIMESTAMP, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class AIModelLog(Base):
    __tablename__ = "ai_model_logs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("scan_history.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        unique=True,
    )
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    top_predictions: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="Array of {label, confidence} objects"
    )
    inference_time_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )

    # ── Relationship ─────────────────────────────────────────────────────
    scan: Mapped["ScanHistory"] = relationship(  # noqa: F821
        "ScanHistory", back_populates="ai_model_log",
    )
