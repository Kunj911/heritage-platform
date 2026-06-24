"""
Admin & Analytics API Router

All endpoints require PlatformAdministrator or higher.
Limited analytics endpoints are available to Moderators and Researchers.

Routes:
  GET  /admin/dashboard          — Executive dashboard summary
  GET  /admin/analytics/users    — User analytics
  GET  /admin/analytics/content  — Content analytics
  GET  /admin/analytics/moderation — Moderation analytics
  GET  /admin/analytics/search   — Search analytics
  GET  /admin/analytics/maps     — GIS analytics
  GET  /admin/analytics/audit    — Audit analytics
  GET  /admin/analytics/trends   — Metric trend series
  GET  /admin/reports            — List saved reports
  POST /admin/reports            — Create saved report
  POST /admin/reports/export     — Trigger async export
  GET  /admin/reports/exports/{id} — Get export status/download
  GET  /admin/system-health      — Live system health check
  GET  /admin/system-health/history — Historical health snapshots
  GET  /admin/users              — User management list
"""
import io
import uuid
import logging
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.services.authorization import AuthorizationService
from app.models.auth import User
from app.models.analytics import (
    AnalyticsReport,
    DashboardWidget,
    MetricSnapshot,
    ReportExport,
    SystemHealthMetric,
)
from app.schemas.analytics import (
    AnalyticsReportCreate,
    AnalyticsReportResponse,
    ReportExportRequest,
    ReportExportResponse,
    SystemHealthResponse,
    SystemHealthMetricResponse,
    DashboardWidgetCreate,
    DashboardWidgetResponse,
    DashboardSummary,
    UserAnalytics,
    ContentAnalytics,
    ModerationAnalytics,
    SearchAnalytics,
    GISAnalytics,
    AuditAnalytics,
    MetricTrend,
)
from app.services.analytics import AnalyticsService
from app.services.system_health import run_system_health_check
from app.services.report_export import generate_report_export

logger = logging.getLogger("app.api.admin")
router = APIRouter(prefix="/admin", tags=["Administration & Analytics"])


# ---------------------------------------------------------------------------
# RBAC Guards (using centralized AuthorizationService)
# ---------------------------------------------------------------------------

def _require_admin(user: User) -> None:
    role_names = [r.name for r in user.roles]
    if not AuthorizationService.has_role(role_names, "PlatformAdministrator"):
        raise HTTPException(status_code=403, detail="PlatformAdministrator access required.")


def _require_moderator(user: User) -> None:
    role_names = [r.name for r in user.roles]
    if not AuthorizationService.has_role(role_names, "Moderator"):
        raise HTTPException(status_code=403, detail="Moderator access required.")


# ---------------------------------------------------------------------------
# 1. Executive Dashboard
# ---------------------------------------------------------------------------

@router.get("/dashboard", response_model=DashboardSummary, status_code=status.HTTP_200_OK)
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardSummary:
    """Executive dashboard — total counts and status across the platform."""
    _require_moderator(current_user)
    svc = AnalyticsService(db)
    return await svc.get_dashboard_summary()


# ---------------------------------------------------------------------------
# 2. User Analytics
# ---------------------------------------------------------------------------

@router.get("/analytics/users", response_model=UserAnalytics, status_code=status.HTTP_200_OK)
async def get_user_analytics(
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserAnalytics:
    """User registration, DAU/MAU, and role distribution analytics."""
    _require_admin(current_user)
    svc = AnalyticsService(db)
    return await svc.get_user_analytics(date_from=date_from, date_to=date_to)


# ---------------------------------------------------------------------------
# 3. Content Analytics
# ---------------------------------------------------------------------------

@router.get("/analytics/content", response_model=ContentAnalytics, status_code=status.HTTP_200_OK)
async def get_content_analytics(
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ContentAnalytics:
    """Heritage asset and contribution analytics."""
    _require_moderator(current_user)
    svc = AnalyticsService(db)
    return await svc.get_content_analytics(date_from=date_from, date_to=date_to)


# ---------------------------------------------------------------------------
# 4. Moderation Analytics
# ---------------------------------------------------------------------------

@router.get("/analytics/moderation", response_model=ModerationAnalytics, status_code=status.HTTP_200_OK)
async def get_moderation_analytics(
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ModerationAnalytics:
    """Review queue, approval/rejection rates, and moderator productivity."""
    _require_moderator(current_user)
    svc = AnalyticsService(db)
    return await svc.get_moderation_analytics(date_from=date_from, date_to=date_to)


# ---------------------------------------------------------------------------
# 5. Search Analytics
# ---------------------------------------------------------------------------

@router.get("/analytics/search", response_model=SearchAnalytics, status_code=status.HTTP_200_OK)
async def get_search_analytics(
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchAnalytics:
    """Search volume, popular queries, and no-result queries."""
    _require_moderator(current_user)
    svc = AnalyticsService(db)
    return await svc.get_search_analytics(date_from=date_from, date_to=date_to)


# ---------------------------------------------------------------------------
# 6. GIS Analytics
# ---------------------------------------------------------------------------

@router.get("/analytics/maps", response_model=GISAnalytics, status_code=status.HTTP_200_OK)
async def get_gis_analytics(
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> GISAnalytics:
    """Map views, nearby/radius searches, and layer usage."""
    _require_moderator(current_user)
    svc = AnalyticsService(db)
    return await svc.get_gis_analytics(date_from=date_from, date_to=date_to)


# ---------------------------------------------------------------------------
# 7. Audit Analytics
# ---------------------------------------------------------------------------

@router.get("/analytics/audit", response_model=AuditAnalytics, status_code=status.HTTP_200_OK)
async def get_audit_analytics(
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AuditAnalytics:
    """User/admin actions and security events from audit log."""
    _require_admin(current_user)
    svc = AnalyticsService(db)
    return await svc.get_audit_analytics(date_from=date_from, date_to=date_to)


# ---------------------------------------------------------------------------
# 8. Metric Trends
# ---------------------------------------------------------------------------

@router.get("/analytics/trends", response_model=MetricTrend, status_code=status.HTTP_200_OK)
async def get_metric_trend(
    metric_name: str = Query(..., description="Metric key e.g. total_users, dau, published_assets"),
    granularity: str = Query("daily", description="hourly | daily | weekly | monthly"),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MetricTrend:
    """Time-series trend data for a named metric."""
    _require_moderator(current_user)
    svc = AnalyticsService(db)
    return await svc.get_metric_trend(
        metric_name=metric_name,
        granularity=granularity,
        date_from=date_from,
        date_to=date_to,
    )


# ---------------------------------------------------------------------------
# 9. Saved Reports
# ---------------------------------------------------------------------------

@router.get("/reports", status_code=status.HTTP_200_OK)
async def list_reports(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """List saved report definitions."""
    _require_moderator(current_user)
    q = (
        select(AnalyticsReport)
        .where(AnalyticsReport.deleted_at.is_(None))
        .order_by(AnalyticsReport.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(q)
    reports = result.scalars().all()
    return {"reports": [AnalyticsReportResponse.model_validate(r) for r in reports], "total": len(reports)}


@router.post("/reports", response_model=AnalyticsReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    payload: AnalyticsReportCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AnalyticsReport:
    """Create a saved report definition."""
    _require_moderator(current_user)
    report = AnalyticsReport(
        id=uuid.uuid4(),
        name=payload.name,
        description=payload.description,
        report_type=payload.report_type,
        date_range_preset=payload.date_range_preset,
        date_from=payload.date_from,
        date_to=payload.date_to,
        filters=payload.filters or {},
        is_public=payload.is_public,
        created_by=current_user.id,
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report


# ---------------------------------------------------------------------------
# 10. Report Export
# ---------------------------------------------------------------------------

@router.post("/reports/export", response_model=ReportExportResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_export(
    payload: ReportExportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Trigger an async report export. Returns export job details."""
    _require_moderator(current_user)

    try:
        export, file_bytes = await generate_report_export(
            db=db,
            report_type=payload.report_type,
            fmt=payload.format,
            requested_by_id=current_user.id,
            parameters={
                "report_type": payload.report_type,
                "format": payload.format,
                "date_range_preset": payload.date_range_preset,
                "date_from": payload.date_from.isoformat() if payload.date_from else None,
                "date_to": payload.date_to.isoformat() if payload.date_to else None,
            },
        )
        return ReportExportResponse.model_validate(export)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.get("/reports/exports/{export_id}/download", status_code=status.HTTP_200_OK)
async def download_export(
    export_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StreamingResponse:
    """Download a completed export file."""
    _require_moderator(current_user)

    result = await db.execute(
        select(ReportExport).where(
            ReportExport.id == export_id,
            ReportExport.deleted_at.is_(None),
        )
    )
    export_row = result.scalars().first()
    if not export_row:
        raise HTTPException(status_code=404, detail="Export not found.")
    if export_row.status != "completed":
        raise HTTPException(status_code=409, detail=f"Export status: {export_row.status}. Not ready for download.")

    # Re-generate the file for streaming (production would serve from S3 URL)
    try:
        _, file_bytes = await generate_report_export(
            db=db,
            report_type=export_row.parameters.get("report_type", "publication"),
            fmt=export_row.format,
            requested_by_id=current_user.id,
            parameters=export_row.parameters,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    content_types = {
        "csv": "text/csv",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "pdf": "application/pdf",
    }
    return StreamingResponse(
        io.BytesIO(file_bytes),
        media_type=content_types.get(export_row.format, "application/octet-stream"),
        headers={"Content-Disposition": f'attachment; filename="report.{export_row.format}"'},
    )


# ---------------------------------------------------------------------------
# 11. System Health
# ---------------------------------------------------------------------------

@router.get("/system-health", response_model=SystemHealthResponse, status_code=status.HTTP_200_OK)
async def get_system_health(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SystemHealthResponse:
    """Live system health check across all components."""
    _require_admin(current_user)
    return await run_system_health_check(db)


@router.get("/system-health/history", status_code=status.HTTP_200_OK)
async def get_health_history(
    component: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Historical system health check results."""
    _require_admin(current_user)
    q = (
        select(SystemHealthMetric)
        .where(SystemHealthMetric.deleted_at.is_(None))
        .order_by(SystemHealthMetric.checked_at.desc())
        .limit(limit)
    )
    if component:
        q = q.where(SystemHealthMetric.component == component)
    result = await db.execute(q)
    metrics = result.scalars().all()
    return {"history": [SystemHealthMetricResponse.model_validate(m) for m in metrics], "total": len(metrics)}


# ---------------------------------------------------------------------------
# 12. User Management (Admin View)
# ---------------------------------------------------------------------------

@router.get("/users", status_code=status.HTTP_200_OK)
async def admin_list_users(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """List all platform users for administrative management."""
    _require_admin(current_user)
    q = select(User).where(User.deleted_at.is_(None)).order_by(User.created_at.desc())
    if search:
        from sqlalchemy import or_
        q = q.where(
            or_(
                User.email.ilike(f"%{search}%"),
                User.display_name.ilike(f"%{search}%"),
            )
        )
    q = q.limit(limit).offset(offset)
    result = await db.execute(q)
    users = result.scalars().all()

    user_list = [
        {
            "id": str(u.id),
            "email": u.email,
            "display_name": u.display_name or "",
            "status": u.status,
            "roles": [r.name for r in (u.roles or [])],
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]
    return {"users": user_list, "total": len(user_list)}
