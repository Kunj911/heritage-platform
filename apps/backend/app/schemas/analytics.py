from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


# ---- Heritage Overview ----

class HeritageOverviewResponse(BaseModel):
    total_members: int = 0
    total_branches: int = 0
    total_stories: int = 0
    total_recipes: int = 0
    total_traditions: int = 0
    total_events: int = 0
    total_documents: int = 0
    total_photos: int = 0
    total_videos: int = 0
    total_migrations: int = 0
    total_heirlooms: int = 0
    total_occupations: int = 0
    total_businesses: int = 0
    total_festivals: int = 0
    total_albums: int = 0
    total_milestones: int = 0
    total_timeline_events: int = 0


# ---- Family Growth Analytics ----

class DecadeCount(BaseModel):
    decade: int
    count: int = 0


class FamilyGrowthResponse(BaseModel):
    members_per_decade: list[DecadeCount] = []
    total_members: int = 0
    branches_per_year: list[DecadeCount] = []


# ---- Migration Analytics ----

class MigrationRoute(BaseModel):
    from_location: str
    to_location: str
    count: int = 0


class MigrationAnalyticsResponse(BaseModel):
    total_migrations: int = 0
    origin_locations: list[str] = []
    destination_locations: list[str] = []
    most_common_routes: list[MigrationRoute] = []
    migrations_per_decade: list[DecadeCount] = []


# ---- Heritage Preservation Score ----

class PreservationScoreResponse(BaseModel):
    total_score: float = 0.0
    stories_score: float = 0.0
    recipes_score: float = 0.0
    archives_score: float = 0.0
    traditions_score: float = 0.0
    events_score: float = 0.0
    migrations_score: float = 0.0
    max_possible: int = 100
    completeness_pct: float = 0.0
    breakdown: dict[str, Any] = {}


# ---- Missing Heritage Detection ----

class MissingHeritageItem(BaseModel):
    category: str
    description: str
    count: int = 0
    severity: str = "medium"


class MissingHeritageResponse(BaseModel):
    members_without_photos: int = 0
    members_without_biographies: int = 0
    branches_without_stories: int = 0
    branches_without_migrations: int = 0
    events_without_archives: int = 0
    recipes_without_media: int = 0
    documents_missing_metadata: int = 0
    unverified_records: int = 0
    items: list[MissingHeritageItem] = []


# ---- Contribution Analytics ----

class ContributionSummaryResponse(BaseModel):
    total_stories: int = 0
    total_recipes: int = 0
    total_events: int = 0
    total_documents: int = 0
    total_photos: int = 0
    total_migrations: int = 0
    total_traditions: int = 0
    top_contributors: list[dict[str, Any]] = []


# ---- Branch Analytics ----

class BranchAnalyticsItem(BaseModel):
    branch_id: UUID
    branch_name: str
    member_count: int = 0
    story_count: int = 0
    heritage_score: int = 0
    founding_date: Optional[str] = None


class BranchAnalyticsResponse(BaseModel):
    largest_branch: Optional[BranchAnalyticsItem] = None
    oldest_branch: Optional[BranchAnalyticsItem] = None
    most_active_branch: Optional[BranchAnalyticsItem] = None
    most_preserved_branch: Optional[BranchAnalyticsItem] = None
    most_documented_branch: Optional[BranchAnalyticsItem] = None
    total_branches: int = 0
    branches: list[BranchAnalyticsItem] = []


# ---- Timeline Analytics ----

class TimelineAnalyticsResponse(BaseModel):
    births_per_decade: list[DecadeCount] = []
    events_per_decade: list[DecadeCount] = []
    migrations_per_decade: list[DecadeCount] = []
    total_births: int = 0
    total_events: int = 0


# ---- Archive Health ----

class ArchiveHealthResponse(BaseModel):
    total_documents: int = 0
    documents_missing_metadata: int = 0
    unverified_records: int = 0
    tagged_records: int = 0
    documents_by_type: dict[str, int] = {}
    completeness_pct: float = 0.0


# ---- Event Analytics ----

class EventAnalyticsResponse(BaseModel):
    total_events: int = 0
    events_by_type: dict[str, int] = {}
    reunion_count: int = 0
    events_per_year: list[DecadeCount] = []


# ---- Tradition Preservation ----

class TraditionAnalyticsResponse(BaseModel):
    total_traditions: int = 0
    traditions_with_media: int = 0
    traditions_without_media: int = 0
    traditions_by_category: dict[str, int] = {}


# ---- Geography Dashboard ----

class GeographyDashboardResponse(BaseModel):
    cities_represented: list[str] = []
    states_represented: list[str] = []
    countries_represented: list[str] = []
    total_locations: int = 0
    migration_spread: dict[str, int] = {}


# ---- Member Engagement ----

class MemberEngagementResponse(BaseModel):
    total_members: int = 0
    members_with_stories: int = 0
    members_with_recipes: int = 0
    members_with_contributions: int = 0


# ---- Analytics Goals ----

class AnalyticsGoalCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    goal_type: str = Field(..., max_length=50)
    target_value: int = 0
    unit: Optional[str] = None


class AnalyticsGoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    target_value: Optional[int] = None
    current_value: Optional[int] = None
    status: Optional[str] = None


class AnalyticsGoalResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    description: Optional[str] = None
    goal_type: str
    target_value: int
    current_value: int
    unit: Optional[str] = None
    status: str
    progress_pct: float = 0.0
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Recommendations ----

class RecommendationResponse(BaseModel):
    id: UUID
    family_id: UUID
    branch_id: Optional[UUID] = None
    title: str
    description: Optional[str] = None
    category: str
    priority: str
    status: str
    created_at: datetime
    resolved_at: Optional[datetime] = None
    branch_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Admin / Platform Analytics Schemas ----

class ComponentHealth(BaseModel):
    component: str
    status: str
    response_time_ms: int = 0
    details: dict[str, Any] = {}
    error_message: Optional[str] = None
    checked_at: datetime


class SystemHealthResponse(BaseModel):
    overall_status: str
    components: list[ComponentHealth] = []
    checked_at: datetime


class SystemHealthMetricResponse(BaseModel):
    id: UUID
    component: str
    status: str
    response_time_ms: Optional[int] = None
    details: dict[str, Any] = {}
    error_message: Optional[str] = None
    checked_at: datetime

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    total_users: int = 0
    active_users_today: int = 0
    total_heritage_assets: int = 0
    published_assets: int = 0
    pending_reviews: int = 0
    pending_verifications: int = 0
    total_media_assets: int = 0
    search_queries_today: int = 0
    map_views_today: int = 0
    notification_delivery_rate: float = 0.0
    system_health: str = "healthy"
    generated_at: datetime


class UserAnalytics(BaseModel):
    total_users: int = 0
    new_users_today: int = 0
    new_users_week: int = 0
    new_users_month: int = 0
    daily_active_users: int = 0
    monthly_active_users: int = 0
    role_distribution: dict[str, int] = {}
    top_regions: list[str] = []


class ContentAnalytics(BaseModel):
    total_assets: int = 0
    published_assets: int = 0
    draft_assets: int = 0
    assets_created_today: int = 0
    assets_created_week: int = 0
    contributions_submitted: int = 0
    contributions_approved: int = 0
    contributions_rejected: int = 0
    contributions_pending: int = 0
    media_uploaded: int = 0
    media_approved: int = 0
    content_by_type: dict[str, int] = {}


class ModerationAnalytics(BaseModel):
    pending_reviews: int = 0
    pending_verifications: int = 0
    approved_today: int = 0
    rejected_today: int = 0
    avg_review_time_hours: float = 0.0
    approval_rate_percent: float = 0.0
    rejection_rate_percent: float = 0.0
    reviews_by_moderator: list[dict[str, Any]] = []
    publication_throughput_week: int = 0


class SearchAnalytics(BaseModel):
    total_searches_today: int = 0
    total_searches_week: int = 0
    popular_queries: list[dict[str, Any]] = []
    no_result_queries: list[dict[str, Any]] = []
    avg_results_per_query: float = 0.0
    autocomplete_usage_percent: float = 0.0
    filter_usage_percent: float = 0.0


class GISAnalytics(BaseModel):
    map_views_today: int = 0
    map_views_week: int = 0
    nearby_searches: int = 0
    radius_searches: int = 0
    top_regions: list[str] = []
    protected_zone_views: int = 0
    layer_usage: dict[str, int] = {}


class AuditAnalytics(BaseModel):
    user_actions_today: int = 0
    admin_actions_today: int = 0
    permission_changes_week: int = 0
    publication_actions_week: int = 0
    security_events_week: int = 0
    recent_events: list[dict[str, Any]] = []


class MetricPoint(BaseModel):
    timestamp: datetime
    value: float = 0.0
    dimension_value: Optional[str] = None


class MetricTrend(BaseModel):
    metric_name: str
    granularity: str = "daily"
    points: list[MetricPoint] = []
    total: int = 0


class AnalyticsReportCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    report_type: str = Field(..., max_length=100)
    date_range_preset: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    filters: dict[str, Any] = {}
    is_public: bool = False


class AnalyticsReportResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    report_type: str
    date_range_preset: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    filters: dict[str, Any] = {}
    is_public: bool = False
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReportExportRequest(BaseModel):
    report_type: str = Field(..., max_length=100)
    format: str = Field(..., max_length=20)
    date_range_preset: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


class ReportExportResponse(BaseModel):
    id: UUID
    report_id: Optional[UUID] = None
    requested_by: UUID
    format: str
    status: str
    file_url: Optional[str] = None
    file_size_bytes: Optional[int] = None
    row_count: Optional[int] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardWidgetCreate(BaseModel):
    widget_type: str = Field(..., max_length=100)
    metric_key: str = Field(..., max_length=100)
    title: str = Field(..., min_length=1, max_length=255)
    position: int = 0
    width: int = 1
    config: dict[str, Any] = {}
    is_visible: bool = True


class DashboardWidgetResponse(BaseModel):
    id: UUID
    user_id: UUID
    widget_type: str
    metric_key: str
    title: str
    position: int
    width: int
    config: dict[str, Any] = {}
    is_visible: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Viewer-Centric Dashboard ----

class ViewerDashboardResponse(BaseModel):
    your_branch_name: Optional[str] = None
    your_stories: int = 0
    your_recipes: int = 0
    your_events: int = 0
    your_documents: int = 0
    your_contributions: int = 0
    your_heritage_impact: int = 0


# ---- Aggregate Heritage Analytics ----

class HeritageAnalyticsResponse(BaseModel):
    overview: HeritageOverviewResponse
    growth: FamilyGrowthResponse
    migration: MigrationAnalyticsResponse
    preservation: PreservationScoreResponse
    missing_heritage: MissingHeritageResponse
    contributions: ContributionSummaryResponse
    branch_analytics: BranchAnalyticsResponse
    timeline: TimelineAnalyticsResponse
    archive_health: ArchiveHealthResponse
    event_analytics: EventAnalyticsResponse
    tradition_analytics: TraditionAnalyticsResponse
    geography: GeographyDashboardResponse
    member_engagement: MemberEngagementResponse
    goals: list[AnalyticsGoalResponse] = []
    recommendations: list[RecommendationResponse] = []
