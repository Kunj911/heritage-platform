"""
Sprint 13 — Analytics & Administration Test Suite
"""
import pytest
import uuid
from datetime import datetime, timezone, timedelta
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.main import app
from app.models.auth import User
from app.models.analytics import (
    AnalyticsReport,
    DashboardWidget,
    MetricSnapshot,
    ReportExport,
    SystemHealthMetric,
)
from app.services.analytics import AnalyticsService
from app.services.system_health import run_system_health_check
from app.services.report_export import generate_report_export


# ---------------------------------------------------------------------------
# Helper: create a test user & get JWT token
# ---------------------------------------------------------------------------

async def get_token_for_role(ac: AsyncClient, email: str, role: str, db: AsyncSession) -> str:
    from app.models.auth import User, Role
    from app.core.security import hash_password

    role_res = await db.execute(select(Role).where(Role.name == role))
    role_obj = role_res.scalars().first()

    user = User(
        id=uuid.uuid4(),
        email=email,
        password_hash=hash_password("Test1234!"),
        email_verified=True,
        status="active",
    )
    if role_obj:
        user.roles = [role_obj]
    db.add(user)
    await db.flush()

    await ac.post("/api/v1/auth/login", json={"email": email, "password": "Test1234!"})
    return str(ac.cookies.get("access_token", ""))


# ---------------------------------------------------------------------------
# 1. Analytics Service
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_dashboard_summary(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    summary = await svc.get_dashboard_summary()
    assert summary.total_users >= 0
    assert summary.active_users_today >= 0
    assert summary.system_health == "healthy"


@pytest.mark.asyncio
async def test_user_analytics(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    analytics = await svc.get_user_analytics()
    assert analytics.total_users >= 0
    assert isinstance(analytics.role_distribution, dict)


@pytest.mark.asyncio
async def test_content_analytics(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    analytics = await svc.get_content_analytics()
    assert analytics.total_assets >= 0
    assert analytics.published_assets >= 0


@pytest.mark.asyncio
async def test_moderation_analytics(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    analytics = await svc.get_moderation_analytics()
    assert analytics.pending_reviews >= 0
    assert analytics.pending_verifications >= 0


@pytest.mark.asyncio
async def test_search_analytics(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    analytics = await svc.get_search_analytics()
    assert analytics.total_searches_today >= 0
    assert isinstance(analytics.popular_queries, list)


@pytest.mark.asyncio
async def test_gis_analytics(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    analytics = await svc.get_gis_analytics()
    assert analytics.map_views_today >= 0
    assert isinstance(analytics.layer_usage, dict)


@pytest.mark.asyncio
async def test_audit_analytics(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    analytics = await svc.get_audit_analytics()
    assert analytics.user_actions_today >= 0
    assert isinstance(analytics.recent_events, list)


@pytest.mark.asyncio
async def test_metric_trend(db_session: AsyncSession):
    svc = AnalyticsService(db_session)
    
    # Save a metric snapshot first
    snapshot = MetricSnapshot(
        id=uuid.uuid4(),
        metric_name="total_users",
        granularity="daily",
        snapshot_at=datetime.now(timezone.utc),
        value=150.0,
    )
    db_session.add(snapshot)
    await db_session.commit()

    trend = await svc.get_metric_trend("total_users", granularity="daily")
    assert trend.metric_name == "total_users"
    assert trend.total > 0
    assert trend.points[0].value == 150.0


# ---------------------------------------------------------------------------
# 2. System Health Service
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_run_system_health_check(db_session: AsyncSession):
    res = await run_system_health_check(db_session)
    assert res.overall_status in ("healthy", "degraded", "unhealthy")
    assert len(res.components) > 0
    
    # Ensure api component is always present and healthy
    api_check = next((c for c in res.components if c.component == "api"), None)
    assert api_check is not None
    assert api_check.status == "healthy"


# ---------------------------------------------------------------------------
# 3. Report Export Service
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_generate_report_export_csv(db_session: AsyncSession):
    from app.models.registry import HeritageAsset
    asset = HeritageAsset(
        id=uuid.uuid4(),
        asset_code="EXP-001",
        title="Export Test Asset",
        slug="export-test-asset",
        heritage_type="tangible",
        preservation_status="intact",
    )
    db_session.add(asset)
    await db_session.commit()

    user_id = uuid.uuid4()
    export, file_bytes = await generate_report_export(
        db=db_session,
        report_type="publication",
        fmt="csv",
        requested_by_id=user_id,
    )
    assert export.status == "completed"
    assert export.format == "csv"
    assert len(file_bytes) > 0
    assert b"id" in file_bytes


# ---------------------------------------------------------------------------
# 4. API Endpoints
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_admin_dashboard_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "admin-dash@test.com", "PlatformAdministrator", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.get("/api/v1/admin/dashboard", headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert "total_users" in data
        assert "system_health" in data


@pytest.mark.asyncio
async def test_admin_dashboard_unauthorized(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "visitor-dash@test.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.get("/api/v1/admin/dashboard", headers=headers)
        # Gated to Moderator or higher, Visitors should get 403 Forbidden
        assert res.status_code == 403


@pytest.mark.asyncio
async def test_admin_analytics_users_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "admin-users-an@test.com", "PlatformAdministrator", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.get("/api/v1/admin/analytics/users", headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert "role_distribution" in data


@pytest.mark.asyncio
async def test_admin_system_health_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "admin-health@test.com", "PlatformAdministrator", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.get("/api/v1/admin/system-health", headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert "overall_status" in data


@pytest.mark.asyncio
async def test_admin_users_list_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "admin-users-lst@test.com", "PlatformAdministrator", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.get("/api/v1/admin/users", headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert "users" in data
        assert data["total"] > 0
