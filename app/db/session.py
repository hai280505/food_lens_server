"""
Database session management.
Provides async engine, async session factory, and a dependency generator.
"""

from typing import AsyncGenerator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session

from app.core.config import settings

# ── Async engine (application runtime) ────────────────────────────────────────
async_engine = create_async_engine(
    settings.async_database_url,
    echo=(settings.APP_ENV == "development"),
    pool_pre_ping=True,
    pool_size=20,
    max_overflow=10,
)

# ── Async session factory ─────────────────────────────────────────────────────
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ── Sync engine (Alembic migrations only) ─────────────────────────────────────
sync_engine = create_engine(
    settings.sync_database_url,
    echo=False,
    pool_pre_ping=True,
)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency — yields an async DB session and ensures cleanup."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
