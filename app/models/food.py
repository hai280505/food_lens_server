"""
Food model — maps to the `foods` table.
"""

import uuid

from sqlalchemy import String, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class Food(Base):
    __tablename__ = "foods"
    __table_args__ = (
        Index("idx_foods_category", "category_id"),
        Index("idx_foods_is_vietnamese", "is_vietnamese"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    category_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("food_categories.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    name_vi: Mapped[str | None] = mapped_column(String(200), nullable=True)
    calories_per_100g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    protein_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    carbs_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    fat_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    fiber_g: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    sodium_mg: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_vietnamese: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # ── Relationships ────────────────────────────────────────────────────
    category: Mapped["FoodCategory"] = relationship(  # noqa: F821
        "FoodCategory", back_populates="foods",
    )
    scan_histories: Mapped[list["ScanHistory"]] = relationship(  # noqa: F821
        "ScanHistory", back_populates="food",
    )
