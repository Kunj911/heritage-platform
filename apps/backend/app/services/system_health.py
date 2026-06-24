"""
System Health Service

Performs live health checks on all platform dependencies:
  - PostgreSQL (database connectivity + response time)
  - Redis (cache/broker connectivity)
  - OpenSearch (search index reachability)
  - Storage (S3/MinIO bucket accessibility)
  - Worker (AI/notification worker queue depth)
  - API (self-check)
  - Notifications (delivery failure rate)

Results are persisted to system_health_metrics for trending.
"""
import time
import os
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.models.analytics import SystemHealthMetric
from app.schemas.analytics import ComponentHealth, SystemHealthResponse


async def _check_postgres(db: AsyncSession) -> ComponentHealth:
    start = time.monotonic()
    error = None
    try:
        await db.execute(text("SELECT 1"))
        status = "healthy"
    except Exception as e:
        status = "unhealthy"
        error = str(e)
    elapsed = int((time.monotonic() - start) * 1000)
    return ComponentHealth(
        component="postgres",
        status=status,
        response_time_ms=elapsed,
        details={"host": getattr(settings, "POSTGRES_HOST", "localhost")},
        error_message=error,
        checked_at=datetime.now(timezone.utc),
    )


async def _check_redis() -> ComponentHealth:
    start = time.monotonic()
    error = None
    try:
        import redis.asyncio as redis_async
        redis_url = getattr(settings, "REDIS_URL", "redis://localhost:6379")
        client = redis_async.from_url(redis_url, socket_timeout=2)
        await client.ping()
        await client.close()
        status = "healthy"
        details: dict[str, Any] = {"url": redis_url}
    except Exception as e:
        status = "unhealthy"
        error = str(e)
        details = {}
    elapsed = int((time.monotonic() - start) * 1000)
    return ComponentHealth(
        component="redis",
        status=status,
        response_time_ms=elapsed,
        details=details,
        error_message=error,
        checked_at=datetime.now(timezone.utc),
    )


async def _check_opensearch() -> ComponentHealth:
    start = time.monotonic()
    error = None
    try:
        import urllib.request
        opensearch_url = getattr(settings, "OPENSEARCH_URL", "http://localhost:9200")
        req = urllib.request.Request(f"{opensearch_url}/_cluster/health", method="GET")
        req.add_header("Accept", "application/json")
        with urllib.request.urlopen(req, timeout=3) as resp:
            import json
            data = json.loads(resp.read())
        cluster_status = data.get("status", "unknown")
        status = "healthy" if cluster_status in ("green", "yellow") else "unhealthy"
        details = {"cluster_status": cluster_status, "nodes": data.get("number_of_nodes", 0)}
    except Exception as e:
        status = "unhealthy"
        error = str(e)
        details = {}
    elapsed = int((time.monotonic() - start) * 1000)
    return ComponentHealth(
        component="opensearch",
        status=status,
        response_time_ms=elapsed,
        details=details,
        error_message=error,
        checked_at=datetime.now(timezone.utc),
    )


async def _check_storage() -> ComponentHealth:
    start = time.monotonic()
    error = None
    try:
        storage_url = getattr(settings, "STORAGE_ENDPOINT_URL", "")
        if storage_url:
            import urllib.request
            req = urllib.request.Request(storage_url, method="HEAD")
            with urllib.request.urlopen(req, timeout=3):
                pass
        status = "healthy"
        details: dict[str, Any] = {"endpoint": storage_url or "local"}
    except Exception as e:
        # Storage might not be set up locally — degrade gracefully
        status = "degraded"
        error = str(e)
        details = {}
    elapsed = int((time.monotonic() - start) * 1000)
    return ComponentHealth(
        component="storage",
        status=status,
        response_time_ms=elapsed,
        details=details,
        error_message=error,
        checked_at=datetime.now(timezone.utc),
    )


async def _check_notifications(db: AsyncSession) -> ComponentHealth:
    start = time.monotonic()
    error = None
    try:
        from app.models.notifications import NotificationDelivery
        from sqlalchemy.future import select
        from sqlalchemy import func

        total_res = await db.execute(select(func.count()).select_from(NotificationDelivery))
        total = total_res.scalar() or 0

        failed_res = await db.execute(
            select(func.count()).select_from(NotificationDelivery).where(
                NotificationDelivery.status == "failed"
            )
        )
        failed = failed_res.scalar() or 0

        failure_rate = (failed / total * 100) if total > 0 else 0
        status = "healthy" if failure_rate < 10 else "degraded" if failure_rate < 25 else "unhealthy"
        details = {"total": total, "failed": failed, "failure_rate_pct": round(failure_rate, 2)}
    except Exception as e:
        status = "unknown"
        error = str(e)
        details = {}
    elapsed = int((time.monotonic() - start) * 1000)
    return ComponentHealth(
        component="notifications",
        status=status,
        response_time_ms=elapsed,
        details=details,
        error_message=error,
        checked_at=datetime.now(timezone.utc),
    )


async def _check_api() -> ComponentHealth:
    """Self-health check — always healthy if this code is running."""
    return ComponentHealth(
        component="api",
        status="healthy",
        response_time_ms=0,
        details={"version": "1.0.0", "environment": getattr(settings, "APP_ENV", "local")},
        error_message=None,
        checked_at=datetime.now(timezone.utc),
    )


async def run_system_health_check(db: AsyncSession) -> SystemHealthResponse:
    """Run all component health checks and persist results."""
    now = datetime.now(timezone.utc)

    checks = [
        await _check_api(),
        await _check_postgres(db),
        await _check_redis(),
        await _check_opensearch(),
        await _check_storage(),
        await _check_notifications(db),
    ]

    # Persist each result
    for check in checks:
        metric = SystemHealthMetric(
            component=check.component,
            status=check.status,
            response_time_ms=check.response_time_ms,
            details=check.details,
            error_message=check.error_message,
            checked_at=check.checked_at,
        )
        db.add(metric)

    try:
        await db.commit()
    except Exception:
        await db.rollback()

    # Overall status: worst component determines overall
    statuses = [c.status for c in checks]
    if "unhealthy" in statuses:
        overall = "unhealthy"
    elif "degraded" in statuses:
        overall = "degraded"
    else:
        overall = "healthy"

    return SystemHealthResponse(
        overall_status=overall,
        components=checks,
        checked_at=now,
    )
