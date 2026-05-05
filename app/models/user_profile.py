"""
UserProfile model — maps to the `user_profiles` table.
"""

import uuid
import enum as python_enum
from datetime import datetime

from sqlalchemy import String, Float, Integer, Enum, TIMESTAMP, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


# ── Python enums mirroring MySQL ENUMs ────────────────────────────────────────

class GenderEnum(str, python_enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class ActivityLevelEnum(str, python_enum.Enum):
    sedentary = "sedentary"
    lightly_active = "lightly_active"
    moderately_active = "moderately_active"
    very_active = "very_active"
    extra_active = "extra_active"


class GoalEnum(str, python_enum.Enum):
    lose_weight = "lose_weight"
    maintain = "maintain"
    gain_weight = "gain_weight"


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        unique=True,
    )
    weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    height_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gender: Mapped[str | None] = mapped_column(
        Enum(GenderEnum, native_enum=True), nullable=True
    )
    activity_level: Mapped[str | None] = mapped_column(
        Enum(ActivityLevelEnum, native_enum=True), nullable=True
    )
    tdee_calories: Mapped[float | None] = mapped_column(Float, nullable=True)
    goal: Mapped[str | None] = mapped_column(
        Enum(GoalEnum, native_enum=True), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        nullable=False,
    )

    # ── Relationship ─────────────────────────────────────────────────────
    user: Mapped["User"] = relationship("User", back_populates="profile")  # noqa: F821
