"""
Food Lens Server — main application entry point.
Configures FastAPI, middleware, and mounts all API routers.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import auth, users, foods, scans, nutrition
from app.api.routes.auth import router as auth_router


# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s │ %(levelname)-8s │ %(name)s │ %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)
    yield
    logger.info("🛑 Shutting down %s", settings.APP_NAME)


# ── Create application ───────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend API for Food Recognition & Nutrition Tracking",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ── CORS middleware ───────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Mount API routers ────────────────────────────────────────────────────────

API_V1 = "/api"

app.include_router(auth.router,      prefix=f"{API_V1}/auth",      tags=["Authentication"])
app.include_router(users.router,     prefix=f"{API_V1}/users",     tags=["Users"])
app.include_router(foods.router,     prefix=f"{API_V1}/foods",     tags=["Foods"])
app.include_router(scans.router,     prefix=f"{API_V1}/scans",     tags=["Scan History"])
app.include_router(nutrition.router, prefix=f"{API_V1}/nutrition", tags=["Nutrition"])


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def health_check():
    """Health check / root endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
