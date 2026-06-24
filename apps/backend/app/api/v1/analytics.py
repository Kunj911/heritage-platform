from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.auth import User
from app.models.family import FamilyMember
from app.schemas.analytics import (
    HeritageOverviewResponse,
    FamilyGrowthResponse,
    MigrationAnalyticsResponse,
    PreservationScoreResponse,
    MissingHeritageResponse,
    ContributionSummaryResponse,
    BranchAnalyticsResponse,
    TimelineAnalyticsResponse,
    ArchiveHealthResponse,
    EventAnalyticsResponse,
    TraditionAnalyticsResponse,
    GeographyDashboardResponse,
    MemberEngagementResponse,
    HeritageAnalyticsResponse,
    ViewerDashboardResponse,
    AnalyticsGoalCreate,
    AnalyticsGoalUpdate,
    AnalyticsGoalResponse,
    RecommendationResponse,
)
from app.services.analytics_service import HeritageAnalyticsService
from app.api.dependencies import require_permission, get_current_user
from sqlalchemy import select

router = APIRouter(tags=["Analytics"])


@router.get("/families/{family_id}/analytics", response_model=HeritageAnalyticsResponse)
async def get_full_analytics(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_full_analytics(family_id)


@router.get("/families/{family_id}/analytics/overview", response_model=HeritageOverviewResponse)
async def get_heritage_overview(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_overview(family_id)


@router.get("/families/{family_id}/analytics/growth", response_model=FamilyGrowthResponse)
async def get_family_growth(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_growth(family_id)


@router.get("/families/{family_id}/analytics/migrations", response_model=MigrationAnalyticsResponse)
async def get_migration_analytics(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_migration_analytics(family_id)


@router.get("/families/{family_id}/analytics/preservation-score", response_model=PreservationScoreResponse)
async def get_preservation_score(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_preservation_score(family_id)


@router.get("/families/{family_id}/analytics/missing-heritage", response_model=MissingHeritageResponse)
async def get_missing_heritage(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_missing_heritage(family_id)


@router.get("/families/{family_id}/analytics/contributions", response_model=ContributionSummaryResponse)
async def get_contributions(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_contributions(family_id)


@router.get("/families/{family_id}/analytics/branches", response_model=BranchAnalyticsResponse)
async def get_branch_analytics(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_branch_analytics(family_id)


@router.get("/families/{family_id}/analytics/timeline", response_model=TimelineAnalyticsResponse)
async def get_timeline_analytics(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_timeline_analytics(family_id)


@router.get("/families/{family_id}/analytics/archive-health", response_model=ArchiveHealthResponse)
async def get_archive_health(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_archive_health(family_id)


@router.get("/families/{family_id}/analytics/events", response_model=EventAnalyticsResponse)
async def get_event_analytics(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_event_analytics(family_id)


@router.get("/families/{family_id}/analytics/traditions", response_model=TraditionAnalyticsResponse)
async def get_tradition_analytics(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_tradition_analytics(family_id)


@router.get("/families/{family_id}/analytics/geography", response_model=GeographyDashboardResponse)
async def get_geography(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_geography(family_id)


@router.get("/families/{family_id}/analytics/engagement", response_model=MemberEngagementResponse)
async def get_member_engagement(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.get_member_engagement(family_id)


# ---- Goals ----

@router.get("/families/{family_id}/analytics/goals", response_model=list[AnalyticsGoalResponse])
async def list_goals(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = HeritageAnalyticsService(db)
    return await service.list_goals(family_id)


@router.post("/families/{family_id}/analytics/goals", response_model=AnalyticsGoalResponse, status_code=status.HTTP_201_CREATED)
async def create_goal(
    family_id: UUID,
    payload: AnalyticsGoalCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.create_goal(family_id, payload, actor=current_user.email)


@router.put("/families/{family_id}/analytics/goals/{goal_id}", response_model=AnalyticsGoalResponse)
async def update_goal(
    family_id: UUID,
    goal_id: UUID,
    payload: AnalyticsGoalUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = HeritageAnalyticsService(db)
    return await service.update_goal(goal_id, payload)


@router.delete("/families/{family_id}/analytics/goals/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(
    family_id: UUID,
    goal_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = HeritageAnalyticsService(db)
    await service.delete_goal(goal_id)


# ---- Recommendations ----

@router.get("/families/{family_id}/analytics/recommendations", response_model=list[RecommendationResponse])
async def get_recommendations(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = HeritageAnalyticsService(db)
    return await service.generate_recommendations(family_id)


# ---- Viewer-Centric Dashboard ----

@router.get("/families/{family_id}/analytics/viewer-dashboard", response_model=ViewerDashboardResponse)
async def get_viewer_dashboard(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    viewer_member_id = None
    if current_user:
        result = await db.execute(
            select(FamilyMember).where(
                FamilyMember.family_id == family_id,
                FamilyMember.user_id == current_user.id,
            )
        )
        member = result.scalars().first()
        if member:
            viewer_member_id = member.id

    service = HeritageAnalyticsService(db)
    if viewer_member_id:
        return await service.get_viewer_dashboard(family_id, viewer_member_id)
    return {
        "your_branch_name": None, "your_stories": 0, "your_recipes": 0,
        "your_events": 0, "your_documents": 0, "your_contributions": 0,
        "your_heritage_impact": 0,
    }
