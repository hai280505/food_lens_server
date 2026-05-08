"""
NutritionRecommendation model — maps to the `nutrition_recommendations` table.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, Float, Boolean, Text, TIMESTAMP, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class NutritionRecommendation(Base):
    __tablename__ = "nutrition_recommendations"
    __table_args__ = (
        Index("idx_recommendations_user", "user_id"),
        Index("idx_recommendations_user_active", "user_id", "is_active"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendation_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_calories: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )

    # ── Relationship ─────────────────────────────────────────────────────
    user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="nutrition_recommendations",
    )
