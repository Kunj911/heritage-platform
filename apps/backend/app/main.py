import logging
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.future import select
import redis.asyncio as redis

from app.core.config import settings
from app.core.logging import setup_logging, RequestIDMiddleware
from app.core.database import get_db, Base, engine
from app.core.exceptions import (
    AppException,
    app_exception_handler,
    validation_exception_handler
)
from app.models.auth import Role, Permission
from app.api.v1.auth import router as auth_router
from app.api.v1.registry import router as registry_router
from app.api.v1.contributions import router as contributions_router
from app.api.v1.media import router as media_router
from app.api.v1.search import router as search_router
from app.api.v1.gis import router as gis_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.ai import router as ai_router
from app.api.v1.admin import router as admin_router
from app.api.v1.milestones import router as milestones_router
from app.api.v1.family import router as family_router
from app.api.v1.family_tree import router as family_tree_router
from app.api.v1.heritage import router as heritage_router
from app.api.v1.timeline import router as timeline_router
from app.api.v1.events import router as events_router
from app.api.v1.branches import router as branches_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.governance import router as governance_router
from app.api.v1.feed import router as feed_router
from app.api.v1.onboarding import router as onboarding_router

logger = logging.getLogger("app.main")



@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info(f"Initializing system lifespans. APP_ENV: {settings.APP_ENV}")

    # Schema is managed by Alembic migrations.
    # Run: alembic upgrade head before starting the application in production.
    logger.info("Schema management delegated to Alembic. Run 'alembic upgrade head' before startup.")

    # Initialize Redis-backed rate limiter
    try:
        redis_client = redis.from_url(settings.REDIS_URL, decode_responses=False)
        await redis_client.ping()
        from app.core.rate_limiter import set_redis_client
        set_redis_client(redis_client)
        logger.info("Redis rate limiter initialized.")
    except Exception as e:
        logger.warning(f"Redis unavailable — rate limiter disabled: {e}")

    yield
    logger.info("Draining connections and shutting down...")

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan
)

# Add request ID middleware first so all downstream handlers have a correlation ID
app.add_middleware(RequestIDMiddleware)

# Enforce standard CORS filters
# In production, replace with specific origins
if settings.APP_ENV == "production":
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Bind custom exceptions handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Register endpoints routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(registry_router, prefix="/api/v1")
app.include_router(contributions_router, prefix="/api/v1")
app.include_router(media_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")
app.include_router(gis_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(milestones_router, prefix="/api/v1")
app.include_router(family_router, prefix="/api/v1")
app.include_router(family_tree_router, prefix="/api/v1")
app.include_router(heritage_router, prefix="/api/v1")
app.include_router(timeline_router, prefix="/api/v1")
app.include_router(events_router, prefix="/api/v1")
app.include_router(branches_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(governance_router, prefix="/api/v1")
app.include_router(feed_router, prefix="/api/v1")
app.include_router(onboarding_router)

@app.get("/health/live", status_code=status.HTTP_200_OK)
async def health_live() -> dict[str, str]:
    return {"status": "alive"}

@app.get("/health/ready", status_code=status.HTTP_200_OK)
async def health_ready(db: AsyncSession = Depends(get_db)) -> dict[str, object]:
    checks = {}
    
    # 1. Verify PostgreSQL transactional database connection
    try:
        await db.execute(text("SELECT 1"))
        checks["postgres"] = "healthy"
    except Exception as e:
        logger.error(f"Readiness check failed for PostgreSQL: {e}")
        checks["postgres"] = "unhealthy"

    # 2. Verify Redis cache/broker connection
    try:
        redis_client = redis.from_url(settings.REDIS_URL, socket_timeout=2)
        await redis_client.ping()
        checks["redis"] = "healthy"
        await redis_client.close()
    except Exception as e:
        logger.error(f"Readiness check failed for Redis: {e}")
        checks["redis"] = "unhealthy"

    # Evaluate all dependencies
    if any(status == "unhealthy" for status in checks.values()):
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "unready", "checks": checks}
        )

    return {"status": "ready", "checks": checks}

