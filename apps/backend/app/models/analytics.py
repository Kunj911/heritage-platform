"""
Analytics & Administration — SQLAlchemy Models

Tables:
  analytics_reports      — saved report definitions
  dashboard_widgets      — user-configured dashboard widget settings
  metric_snapshots       — time-series metric values for trend charts
  report_exports         — async export jobs (CSV / XLSX / PDF)
  system_health_metrics  — periodic system health check results
"""
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, Uuid, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AnalyticsReport(Base):
    """Saved report definitions with configurable parameters."""
    __tablename__ = "analytics_reports"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # report_type: user_activity | contribution | moderation | search | gis | publication | audit
    report_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Date range configuration
    date_range_preset: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # last_7d | last_30d | last_90d | custom
    date_from: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    date_to: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Filters and grouping
    filters: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    group_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Cached result
    last_result: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    last_generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Ownership
    created_by: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_scheduled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    schedule_cron: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    creator = relationship("User", foreign_keys=[created_by])
    exports = relationship("ReportExport", back_populates="report", cascade="all, delete-orphan")


class DashboardWidget(Base):
    """User-configured dashboard widget layout and settings."""
    __tablename__ = "dashboard_widgets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # Which admin this widget belongs to
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # widget_type: metric_card | trend_chart | bar_chart | pie_chart | table | heatmap | timeline
    widget_type: Mapped[str] = mapped_column(String(100), nullable=False)

    # metric_key: total_users | active_users | heritage_assets | published_assets |
    #             pending_reviews | media_assets | search_volume | map_views | system_health
    metric_key: Mapped[str] = mapped_column(String(100), nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    width: Mapped[int] = mapped_column(Integer, default=1, nullable=False)  # grid columns (1-4)

    # Widget config (date_range, grouping, chart options)
    config: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    user = relationship("User", foreign_keys=[user_id])


class MetricSnapshot(Base):
    """
    Time-series snapshots of platform metrics.
    Captured periodically (hourly/daily) for trend visualisations.
    """
    __tablename__ = "metric_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # metric_name: total_users | dau | mau | heritage_assets | published_assets |
    #              pending_reviews | contributions_submitted | search_volume | map_views |
    #              notification_sent | media_uploaded
    metric_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # granularity: hourly | daily | weekly | monthly
    granularity: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    # The point-in-time this snapshot covers
    snapshot_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)

    # Numeric value
    value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    # Optional breakdown (e.g. by role, by region, by status)
    dimension: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    dimension_value: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Extra context
    extra_metadata: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class ReportExport(Base):
    """
    Async export jobs for reports.
    Supports: csv | xlsx | pdf
    """
    __tablename__ = "report_exports"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    report_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("analytics_reports.id", ondelete="SET NULL"), nullable=True, index=True)
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # format: csv | xlsx | pdf
    format: Mapped[str] = mapped_column(String(20), nullable=False)

    # status: queued | processing | completed | failed
    status: Mapped[str] = mapped_column(String(50), default="queued", nullable=False, index=True)

    # Where the export file is stored
    file_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    file_size_bytes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    row_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Export parameters snapshot
    parameters: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # 24h expiry for download links
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    report = relationship("AnalyticsReport", back_populates="exports")
    requester = relationship("User", foreign_keys=[requested_by])


class AnalyticsGoal(Base):
    """Preservation goals for families to track heritage preservation progress."""
    __tablename__ = "analytics_goals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    goal_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    target_value: Mapped[int] = mapped_column(Integer, default=0)
    current_value: Mapped[int] = mapped_column(Integer, default=0)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", foreign_keys=[family_id])

    __table_args__ = (
        Index("ix_analytics_goals_family", "family_id"),
        Index("ix_analytics_goals_type", "family_id", "goal_type"),
    )


class Recommendation(Base):
    """Rule-based preservation recommendations for families."""
    __tablename__ = "analytics_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False, index=True)
    branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="medium")
    status: Mapped[str] = mapped_column(String(20), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    family = relationship("Family", foreign_keys=[family_id])
    branch = relationship("FamilyBranch", foreign_keys=[branch_id])

    __table_args__ = (
        Index("ix_analytics_rec_family", "family_id"),
        Index("ix_analytics_rec_category", "family_id", "category"),
    )


class SystemHealthMetric(Base):
    """
    Periodic system health check results.
    Each row = one check run for one component.
    """
    __tablename__ = "system_health_metrics"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # component: api | postgres | redis | opensearch | storage | worker | notifications
    component: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # status: healthy | degraded | unhealthy | unknown
    status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    # Response time in milliseconds
    response_time_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Extra details (version, connection count, queue depth, etc.)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
