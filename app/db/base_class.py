"""
Declarative base class for all SQLAlchemy ORM models.
Kept in a separate file to avoid circular imports.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class inherited by every ORM model."""
    pass
