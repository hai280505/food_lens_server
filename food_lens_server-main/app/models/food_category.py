"""
FoodCategory model — maps to the `food_categories` table.
"""

import uuid

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class FoodCategory(Base):
    __tablename__ = "food_categories"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    name_vi: Mapped[str] = mapped_column(String(100), nullable=False)
    icon_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # ── Relationship ─────────────────────────────────────────────────────
    foods: Mapped[list["Food"]] = relationship(  # noqa: F821
        "Food", back_populates="category",
    )
