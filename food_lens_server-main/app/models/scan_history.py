"""
ScanHistory model — maps to the `scan_history` table.
"""

import uuid
import enum as python_enum
from datetime import datetime, date, time

from sqlalchemy import String, Float, Enum, Date, Time, TIMESTAMP, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class MealTypeEnum(str, python_enum.Enum):
    breakfast = "breakfast"
    lunch = "lunch"
    dinner = "dinner"
    snack = "snack"
    other = "other"


class ScanHistory(Base):
    __tablename__ = "scan_history"
    __table_args__ = (
        Index("idx_scan_history_user", "user_id"),
        Index("idx_scan_history_food", "food_id"),
        Index("idx_scan_history_date", "eaten_date"),
        Index("idx_scan_history_user_date", "user_id", "eaten_date"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    food_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("foods.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    portion_grams: Mapped[float] = mapped_column(Float, nullable=False, default=100)
    total_calories: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    confidence_score: Mapped[float | None] = mapped_column(
        Float, nullable=True, comment="0.0 - 1.0"
    )
    meal_type: Mapped[str] = mapped_column(
        Enum(MealTypeEnum, native_enum=True), nullable=False, default=MealTypeEnum.other
    )
    eaten_date: Mapped[date] = mapped_column(Date, nullable=False)
    eaten_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )

    # ── Relationships ────────────────────────────────────────────────────
    user: Mapped["User"] = relationship("User", back_populates="scan_histories")  # noqa: F821
    food: Mapped["Food"] = relationship("Food", back_populates="scan_histories")  # noqa: F821
    ai_model_log: Mapped["AIModelLog"] = relationship(  # noqa: F821
        "AIModelLog", back_populates="scan", uselist=False,
        cascade="all, delete-orphan",
    )
