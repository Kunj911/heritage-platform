from fastapi import APIRouter, Depends, status, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.auth import User
from app.models.family_tree import Person
from app.schemas.heritage import (
    TimelineEventCreate, TimelineEventUpdate, TimelineEventResponse,
    FamilyMilestoneCreate, FamilyMilestoneUpdate, FamilyMilestoneResponse,
    MasterTimelineResponse, LifeJourneyResponse, BranchTimelineResponse,
    FamilyGrowthResponse, TimelineDashboardWidgetResponse,
    EVENT_TYPES,
)
from app.services.timeline import TimelineEventService, TimelineQueryService, FamilyMilestoneService
from app.api.dependencies import require_permission, get_current_user
from app.services.viewer_relationships import ViewerRelationshipService

router = APIRouter(tags=["Timeline"])


# ============================================================
# Timeline Events CRUD
# ============================================================

@router.post("/families/{family_id}/timeline", response_model=TimelineEventResponse, status_code=status.HTTP_201_CREATED)
async def create_timeline_event(
    family_id: UUID,
    payload: TimelineEventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> TimelineEventResponse:
    service = TimelineEventService(db)
    event = await service.create_event(family_id, payload, actor=current_user.email)
    return TimelineEventResponse.model_validate(event)


@router.get("/families/{family_id}/timeline/{event_id}", response_model=TimelineEventResponse)
async def get_timeline_event(
    family_id: UUID,
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> TimelineEventResponse:
    service = TimelineEventService(db)
    event = await service.get_event(event_id)
    return TimelineEventResponse.model_validate(event)


@router.put("/families/{family_id}/timeline/{event_id}", response_model=TimelineEventResponse)
async def update_timeline_event(
    family_id: UUID,
    event_id: UUID,
    payload: TimelineEventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> TimelineEventResponse:
    service = TimelineEventService(db)
    event = await service.update_event(event_id, payload)
    return TimelineEventResponse.model_validate(event)


@router.delete("/families/{family_id}/timeline/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_timeline_event(
    family_id: UUID,
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = TimelineEventService(db)
    await service.delete_event(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Master Timeline (aggregated)
# ============================================================

@router.get("/families/{family_id}/timeline", response_model=MasterTimelineResponse)
async def get_master_timeline(
    family_id: UUID,
    event_type: Optional[str] = Query(None),
    year: Optional[int] = Query(None),
    decade: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = TimelineQueryService(db)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    return await service.get_master_timeline(
        family_id, event_type=event_type, year=year, decade=decade, viewer_person=viewer_person,
    )


# ============================================================
# Timeline Search
# ============================================================

@router.get("/families/{family_id}/timeline/search")
async def search_timeline(
    family_id: UUID,
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list:
    service = TimelineQueryService(db)
    return await service.search_timeline(family_id, q)


# ============================================================
# Life Journey
# ============================================================

@router.get("/families/{family_id}/members/{member_id}/journey", response_model=LifeJourneyResponse)
async def get_life_journey(
    family_id: UUID,
    member_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = TimelineQueryService(db)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    return await service.get_life_journey(member_id, family_id, viewer_person=viewer_person)


# ============================================================
# Branch Timeline
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/timeline", response_model=BranchTimelineResponse)
async def get_branch_timeline(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = TimelineQueryService(db)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    return await service.get_branch_timeline(branch_id, family_id, viewer_person=viewer_person)


# ============================================================
# Family Growth
# ============================================================

@router.get("/families/{family_id}/growth", response_model=FamilyGrowthResponse)
async def get_family_growth(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = TimelineQueryService(db)
    return await service.get_family_growth(family_id)


# ============================================================
# Timeline Dashboard Widget
# ============================================================

@router.get("/families/{family_id}/timeline/widget", response_model=TimelineDashboardWidgetResponse)
async def get_timeline_widget(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = TimelineQueryService(db)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    return await service.get_dashboard_widget(family_id, viewer_person=viewer_person)


# ============================================================
# Milestones
# ============================================================

@router.post("/families/{family_id}/milestones", response_model=FamilyMilestoneResponse, status_code=status.HTTP_201_CREATED)
async def create_milestone(
    family_id: UUID,
    payload: FamilyMilestoneCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyMilestoneResponse:
    service = FamilyMilestoneService(db)
    milestone = await service.create_milestone(family_id, payload, actor=current_user.email)
    return FamilyMilestoneResponse.model_validate(milestone)


@router.get("/families/{family_id}/milestones", response_model=list[FamilyMilestoneResponse])
async def list_milestones(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyMilestoneResponse]:
    service = TimelineQueryService(db)
    milestones = await service.get_milestones(family_id)
    return [FamilyMilestoneResponse.model_validate(m) for m in milestones]


@router.put("/milestones/{milestone_id}", response_model=FamilyMilestoneResponse)
async def update_milestone(
    milestone_id: UUID,
    payload: FamilyMilestoneUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyMilestoneResponse:
    service = FamilyMilestoneService(db)
    milestone = await service.update_milestone(milestone_id, payload)
    return FamilyMilestoneResponse.model_validate(milestone)


@router.delete("/milestones/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_milestone(
    milestone_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyMilestoneService(db)
    await service.delete_milestone(milestone_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Timeline Event Types
# ============================================================

@router.get("/timeline/event-types", response_model=list[str])
async def list_event_types(
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[str]:
    return EVENT_TYPES
