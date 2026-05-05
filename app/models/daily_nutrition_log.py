"""
DailyNutritionLog model — maps to the `daily_nutrition_log` table.
"""

import uuid
from datetime import datetime, date

from sqlalchemy import String, Float, Date, TIMESTAMP, ForeignKey, UniqueConstraint, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class DailyNutritionLog(Base):
    __tablename__ = "daily_nutrition_log"
    __table_args__ = (
        UniqueConstraint("user_id", "log_date", name="uq_daily_log_user_date"),
        Index("idx_daily_log_date", "log_date"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    log_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_calories: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    total_protein_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    total_carbs_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    total_fat_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    calorie_goal: Mapped[float | None] = mapped_column(Float, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        nullable=False,
    )

    # ── Relationship ─────────────────────────────────────────────────────
    user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="daily_nutrition_logs",
    )
