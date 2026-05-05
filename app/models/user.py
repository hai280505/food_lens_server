"""
User model — maps to the `users` table.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, TIMESTAMP, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    firebase_uid: Mapped[str | None] = mapped_column(String(255), unique=True, index=True, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )   
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    profile: Mapped["UserProfile"] = relationship(                     # noqa: F821
        "UserProfile", back_populates="user", uselist=False,
        cascade="all, delete-orphan",
    )
    scan_histories: Mapped[list["ScanHistory"]] = relationship(        # noqa: F821
        "ScanHistory", back_populates="user", cascade="all, delete-orphan",
    )
    daily_nutrition_logs: Mapped[list["DailyNutritionLog"]] = relationship(  # noqa: F821
        "DailyNutritionLog", back_populates="user", cascade="all, delete-orphan",
    )
    nutrition_recommendations: Mapped[list["NutritionRecommendation"]] = relationship(  # noqa: F821
        "NutritionRecommendation", back_populates="user", cascade="all, delete-orphan",
    )
