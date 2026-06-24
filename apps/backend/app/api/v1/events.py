from fastapi import APIRouter, Depends, status, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.family import FamilyEvent, FamilyMember, EventGuest, CalendarEntry
from app.models.family_branch import FamilyBranch
from app.models.auth import User
from app.models.family_tree import Person
from app.schemas.heritage import (
    FamilyEventCreateExtended,
    FamilyEventUpdateExtended,
    FamilyEventResponseExtended,
    EventGuestCreate,
    EventGuestUpdate,
    EventGuestResponse,
    EventDiscussionCreate,
    EventDiscussionResponse,
    EventTaskCreate,
    EventTaskUpdate,
    EventTaskResponse,
    EventBudgetItemCreate,
    EventBudgetItemUpdate,
    EventBudgetItemResponse,
    EventMediaCreate,
    EventMediaResponse,
    EventAnnouncementCreate,
    EventAnnouncementResponse,
    BranchParticipationCreate,
    BranchParticipationUpdate,
    BranchParticipationResponse,
    EventArchiveCreate,
    EventArchiveResponse,
    CalendarEntryCreate,
    CalendarEntryUpdate,
    CalendarEntryResponse,
    EventDetailResponse,
    EventCenterResponse,
    CalendarResponse,
    BirthdayAnniversaryEngineResponse,
    EVENT_TYPES_FULL,
    EVENT_STATUSES,
)
from app.services.events import (
    EventsService,
    EventGuestService,
    EventDiscussionService,
    EventTaskService,
    EventBudgetService,
    EventMediaService,
    EventAnnouncementService,
    BranchParticipationService,
    EventArchiveService,
    CalendarService,
    BirthdayAnniversaryEngine,
)
from app.services.viewer_relationships import ViewerRelationshipService
from app.api.dependencies import require_permission, get_current_user

router = APIRouter(tags=["Events"])


# ============================================================
# Events CRUD
# ============================================================

@router.post("/families/{family_id}/events", response_model=FamilyEventResponseExtended, status_code=status.HTTP_201_CREATED)
async def create_event(
    family_id: UUID,
    payload: FamilyEventCreateExtended,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyEventResponseExtended:
    service = EventsService(db)
    event = await service.create_event(family_id, payload, actor=current_user.email)
    return FamilyEventResponseExtended.model_validate(event)


@router.get("/families/{family_id}/events/center", response_model=EventCenterResponse)
async def event_center(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> EventCenterResponse:
    service = EventsService(db)
    data = await service.get_event_center(family_id)
    return EventCenterResponse(
        upcoming=[FamilyEventResponseExtended.model_validate(e) for e in data["upcoming"]],
        ongoing=[FamilyEventResponseExtended.model_validate(e) for e in data["ongoing"]],
        past=[FamilyEventResponseExtended.model_validate(e) for e in data["past"]],
        reunions=[FamilyEventResponseExtended.model_validate(e) for e in data["reunions"]],
        total=data["total"],
    )


@router.get("/families/{family_id}/events", response_model=list[FamilyEventResponseExtended])
async def list_events(
    family_id: UUID,
    status: Optional[str] = Query(None),
    event_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyEventResponseExtended]:
    service = EventsService(db)
    events = await service.list_events(family_id, status=status, event_type=event_type)
    return [FamilyEventResponseExtended.model_validate(e) for e in events]


@router.get("/families/{family_id}/events/search", response_model=list[FamilyEventResponseExtended])
async def search_events(
    family_id: UUID,
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyEventResponseExtended]:
    service = EventsService(db)
    events = await service.search_events(family_id, q)
    return [FamilyEventResponseExtended.model_validate(e) for e in events]


@router.get("/events/{event_id}", response_model=EventDetailResponse)
async def get_event_detail(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> EventDetailResponse:
    svc = EventsService(db)
    event = await svc.get_event(event_id)

    guest_svc = EventGuestService(db)
    guests_raw = await guest_svc.list_guests(event_id)

    disc_svc = EventDiscussionService(db)
    discussions_raw = await disc_svc.list_discussions(event_id)

    task_svc = EventTaskService(db)
    tasks_raw = await task_svc.list_tasks(event_id)

    budget_svc = EventBudgetService(db)
    budget_raw = await budget_svc.list_budget_items(event_id)

    media_svc = EventMediaService(db)
    media_raw = await media_svc.list_media(event_id)

    ann_svc = EventAnnouncementService(db)
    ann_raw = await ann_svc.list_announcements(event_id)

    branch_svc = BranchParticipationService(db)
    branch_raw = await branch_svc.list_participations(event_id)

    archive_svc = EventArchiveService(db)
    archive_raw = await archive_svc.get_archive(event_id)

    async def enrich_guest(g: EventGuest) -> dict:
        data = EventGuestResponse.model_validate(g).model_dump()
        name = await svc._get_member_name(g.member_id)
        data["member_name"] = name
        return data

    guests = [await enrich_guest(g) for g in guests_raw]
    discussions = [EventDiscussionResponse.model_validate(d) for d in discussions_raw]
    tasks = [EventTaskResponse.model_validate(t) for t in tasks_raw]
    budget_items = [EventBudgetItemResponse.model_validate(b) for b in budget_raw]
    media_items = [EventMediaResponse.model_validate(m) for m in media_raw]
    announcements = [EventAnnouncementResponse.model_validate(a) for a in ann_raw]

    branch_participations = []
    for bp in branch_raw:
        bp_data = BranchParticipationResponse.model_validate(bp).model_dump()
        bn = await svc._get_branch_name(bp.branch_id)
        bp_data["branch_name"] = bn
        branch_participations.append(bp_data)

    archives_data = [EventArchiveResponse.model_validate(a) for a in [archive_raw] if a] if archive_raw else []

    return EventDetailResponse(
        event=FamilyEventResponseExtended.model_validate(event),
        guests=guests,
        discussions=discussions,
        tasks=tasks,
        budget_items=budget_items,
        media_items=media_items,
        announcements=announcements,
        branch_participations=branch_participations,
        archives=archives_data,
    )


@router.put("/events/{event_id}", response_model=FamilyEventResponseExtended)
async def update_event(
    event_id: UUID,
    payload: FamilyEventUpdateExtended,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyEventResponseExtended:
    service = EventsService(db)
    event = await service.update_event(event_id, payload)
    return FamilyEventResponseExtended.model_validate(event)


@router.delete("/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = EventsService(db)
    await service.delete_event(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/events/types", response_model=list[str])
async def event_types() -> list[str]:
    return EVENT_TYPES_FULL


@router.get("/events/statuses", response_model=list[str])
async def event_statuses() -> list[str]:
    return EVENT_STATUSES


# ============================================================
# Event Guests / RSVP
# ============================================================

@router.get("/events/{event_id}/guests", response_model=list[EventGuestResponse])
async def list_guests(
    event_id: UUID,
    rsvp_status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[EventGuestResponse]:
    svc = EventGuestService(db)
    guests = await svc.list_guests(event_id, rsvp_status=rsvp_status)
    results = []
    for g in guests:
        data = EventGuestResponse.model_validate(g).model_dump()
        name = await svc._get_member_name(g.member_id)
        data["member_name"] = name
        results.append(data)
    return results


@router.post("/events/{event_id}/guests", response_model=EventGuestResponse, status_code=status.HTTP_201_CREATED)
async def add_guest(
    event_id: UUID,
    payload: EventGuestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventGuestResponse:
    svc = EventGuestService(db)
    guest = await svc.add_guest(event_id, payload, actor=current_user.email)
    data = EventGuestResponse.model_validate(guest).model_dump()
    name = await svc._get_member_name(guest.member_id)
    data["member_name"] = name
    return data


@router.post("/events/{event_id}/guests/bulk", response_model=list[EventGuestResponse], status_code=status.HTTP_201_CREATED)
async def bulk_invite(
    event_id: UUID,
    member_ids: list[UUID],
    invited_via: str = "notification",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> list[EventGuestResponse]:
    svc = EventGuestService(db)
    guests = await svc.bulk_invite(event_id, member_ids, invited_via, actor=current_user.email)
    results = []
    for g in guests:
        data = EventGuestResponse.model_validate(g).model_dump()
        name = await svc._get_member_name(g.member_id)
        data["member_name"] = name
        results.append(data)
    return results


@router.put("/events/guests/{guest_id}", response_model=EventGuestResponse)
async def update_guest(
    guest_id: UUID,
    payload: EventGuestUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> EventGuestResponse:
    svc = EventGuestService(db)
    guest = await svc.update_guest(guest_id, payload)
    data = EventGuestResponse.model_validate(guest).model_dump()
    name = await svc._get_member_name(guest.member_id)
    data["member_name"] = name
    return data


@router.delete("/events/guests/{guest_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_guest(
    guest_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventGuestService(db)
    await svc.remove_guest(guest_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/events/{event_id}/guests/summary")
async def guest_summary(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    svc = EventGuestService(db)
    return await svc.get_rsvp_summary(event_id)


# ============================================================
# Event Discussions
# ============================================================

@router.get("/events/{event_id}/discussions", response_model=list[EventDiscussionResponse])
async def list_discussions(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[EventDiscussionResponse]:
    svc = EventDiscussionService(db)
    discs = await svc.list_discussions(event_id)
    return [EventDiscussionResponse.model_validate(d) for d in discs]


@router.post("/events/{event_id}/discussions", response_model=EventDiscussionResponse, status_code=status.HTTP_201_CREATED)
async def create_discussion(
    event_id: UUID,
    payload: EventDiscussionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventDiscussionResponse:
    svc = EventDiscussionService(db)
    disc = await svc.create_discussion(event_id, payload, actor=current_user.email)
    return EventDiscussionResponse.model_validate(disc)


@router.delete("/events/discussions/{discussion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_discussion(
    discussion_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventDiscussionService(db)
    await svc.delete_discussion(discussion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Event Tasks
# ============================================================

@router.get("/events/{event_id}/tasks", response_model=list[EventTaskResponse])
async def list_tasks(
    event_id: UUID,
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[EventTaskResponse]:
    svc = EventTaskService(db)
    tasks = await svc.list_tasks(event_id, status=status)
    return [EventTaskResponse.model_validate(t) for t in tasks]


@router.post("/events/{event_id}/tasks", response_model=EventTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    event_id: UUID,
    payload: EventTaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventTaskResponse:
    svc = EventTaskService(db)
    task = await svc.create_task(event_id, payload, actor=current_user.email)
    return EventTaskResponse.model_validate(task)


@router.put("/events/tasks/{task_id}", response_model=EventTaskResponse)
async def update_task(
    task_id: UUID,
    payload: EventTaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> EventTaskResponse:
    svc = EventTaskService(db)
    task = await svc.update_task(task_id, payload)
    return EventTaskResponse.model_validate(task)


@router.delete("/events/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventTaskService(db)
    await svc.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Event Budget
# ============================================================

@router.get("/events/{event_id}/budget", response_model=list[EventBudgetItemResponse])
async def list_budget_items(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[EventBudgetItemResponse]:
    svc = EventBudgetService(db)
    items = await svc.list_budget_items(event_id)
    return [EventBudgetItemResponse.model_validate(i) for i in items]


@router.get("/events/{event_id}/budget/summary")
async def budget_summary(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    svc = EventBudgetService(db)
    return await svc.get_budget_summary(event_id)


@router.post("/events/{event_id}/budget", response_model=EventBudgetItemResponse, status_code=status.HTTP_201_CREATED)
async def add_budget_item(
    event_id: UUID,
    payload: EventBudgetItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventBudgetItemResponse:
    svc = EventBudgetService(db)
    item = await svc.add_budget_item(event_id, payload)
    return EventBudgetItemResponse.model_validate(item)


@router.put("/events/budget/{item_id}", response_model=EventBudgetItemResponse)
async def update_budget_item(
    item_id: UUID,
    payload: EventBudgetItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> EventBudgetItemResponse:
    svc = EventBudgetService(db)
    item = await svc.update_budget_item(item_id, payload)
    return EventBudgetItemResponse.model_validate(item)


@router.delete("/events/budget/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget_item(
    item_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventBudgetService(db)
    await svc.delete_budget_item(item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Event Media
# ============================================================

@router.get("/events/{event_id}/media", response_model=list[EventMediaResponse])
async def list_event_media(
    event_id: UUID,
    media_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[EventMediaResponse]:
    svc = EventMediaService(db)
    items = await svc.list_media(event_id, media_type=media_type)
    return [EventMediaResponse.model_validate(m) for m in items]


@router.get("/events/{event_id}/media/summary")
async def media_summary(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    svc = EventMediaService(db)
    return await svc.get_gallery_summary(event_id)


@router.post("/events/{event_id}/media", response_model=EventMediaResponse, status_code=status.HTTP_201_CREATED)
async def add_event_media(
    event_id: UUID,
    payload: EventMediaCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventMediaResponse:
    svc = EventMediaService(db)
    item = await svc.add_media(event_id, payload, actor=current_user.email)
    return EventMediaResponse.model_validate(item)


@router.delete("/events/media/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event_media(
    media_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventMediaService(db)
    await svc.delete_media(media_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Event Announcements
# ============================================================

@router.get("/events/{event_id}/announcements", response_model=list[EventAnnouncementResponse])
async def list_announcements(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[EventAnnouncementResponse]:
    svc = EventAnnouncementService(db)
    anns = await svc.list_announcements(event_id)
    return [EventAnnouncementResponse.model_validate(a) for a in anns]


@router.post("/events/{event_id}/announcements", response_model=EventAnnouncementResponse, status_code=status.HTTP_201_CREATED)
async def create_announcement(
    event_id: UUID,
    payload: EventAnnouncementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventAnnouncementResponse:
    svc = EventAnnouncementService(db)
    ann = await svc.create_announcement(event_id, payload, actor=current_user.email)
    return EventAnnouncementResponse.model_validate(ann)


@router.delete("/events/announcements/{announcement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_announcement(
    announcement_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventAnnouncementService(db)
    await svc.delete_announcement(announcement_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Branch Participation
# ============================================================

@router.get("/events/{event_id}/branches", response_model=list[BranchParticipationResponse])
async def list_branch_participations(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchParticipationResponse]:
    svc = BranchParticipationService(db)
    parts = await svc.list_participations(event_id)
    results = []
    for bp in parts:
        data = BranchParticipationResponse.model_validate(bp).model_dump()
        bn = await svc._get_branch_name(bp.branch_id)
        data["branch_name"] = bn
        results.append(data)
    return results


@router.post("/events/{event_id}/branches", response_model=BranchParticipationResponse, status_code=status.HTTP_201_CREATED)
async def add_branch_participation(
    event_id: UUID,
    payload: BranchParticipationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchParticipationResponse:
    svc = BranchParticipationService(db)
    bp = await svc.add_participation(event_id, payload)
    data = BranchParticipationResponse.model_validate(bp).model_dump()
    bn = await svc._get_branch_name(bp.branch_id)
    data["branch_name"] = bn
    return data


@router.put("/events/branches/{participation_id}", response_model=BranchParticipationResponse)
async def update_branch_participation(
    participation_id: UUID,
    payload: BranchParticipationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> BranchParticipationResponse:
    svc = BranchParticipationService(db)
    bp = await svc.update_participation(participation_id, payload)
    data = BranchParticipationResponse.model_validate(bp).model_dump()
    bn = await svc._get_branch_name(bp.branch_id)
    data["branch_name"] = bn
    return data


@router.delete("/events/branches/{participation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_branch_participation(
    participation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = BranchParticipationService(db)
    await svc.remove_participation(participation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Event Archive
# ============================================================

@router.get("/events/{event_id}/archive", response_model=Optional[EventArchiveResponse])
async def get_event_archive(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> Optional[EventArchiveResponse]:
    svc = EventArchiveService(db)
    archive = await svc.get_archive(event_id)
    if not archive:
        return None
    return EventArchiveResponse.model_validate(archive)


@router.post("/events/{event_id}/archive", response_model=EventArchiveResponse, status_code=status.HTTP_201_CREATED)
async def create_event_archive(
    event_id: UUID,
    payload: EventArchiveCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> EventArchiveResponse:
    svc = EventArchiveService(db)
    archive = await svc.create_archive(event_id, payload)
    return EventArchiveResponse.model_validate(archive)


@router.delete("/events/archive/{archive_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event_archive(
    archive_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = EventArchiveService(db)
    await svc.delete_archive(archive_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Calendar
# ============================================================

@router.get("/families/{family_id}/calendar", response_model=CalendarResponse)
async def list_calendar(
    family_id: UUID,
    entry_type: Optional[str] = Query(None),
    year: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> CalendarResponse:
    svc = CalendarService(db)
    entries = await svc.list_entries(family_id, entry_type=entry_type, year=year)
    return CalendarResponse(
        entries=[CalendarEntryResponse.model_validate(e) for e in entries],
        total=len(entries),
        months=[],
    )


@router.post("/families/{family_id}/calendar", response_model=CalendarEntryResponse, status_code=status.HTTP_201_CREATED)
async def create_calendar_entry(
    family_id: UUID,
    payload: CalendarEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> CalendarEntryResponse:
    svc = CalendarService(db)
    entry = await svc.create_entry(family_id, payload)
    return CalendarEntryResponse.model_validate(entry)


@router.put("/calendar/{entry_id}", response_model=CalendarEntryResponse)
async def update_calendar_entry(
    entry_id: UUID,
    payload: CalendarEntryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> CalendarEntryResponse:
    svc = CalendarService(db)
    entry = await svc.update_entry(entry_id, payload)
    return CalendarEntryResponse.model_validate(entry)


@router.delete("/calendar/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_calendar_entry(
    entry_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    svc = CalendarService(db)
    await svc.delete_entry(entry_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Birthday & Anniversary Engine
# ============================================================

@router.post("/families/{family_id}/calendar/generate", response_model=BirthdayAnniversaryEngineResponse)
async def generate_calendar_entries(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BirthdayAnniversaryEngineResponse:
    svc = BirthdayAnniversaryEngine(db)
    result = await svc.generate(family_id)
    return BirthdayAnniversaryEngineResponse(
        generated=result["generated"],
        entries=[CalendarEntryResponse.model_validate(e) for e in result["entries"]],
    )


# ============================================================
# Reunions
# ============================================================

@router.get("/families/{family_id}/reunions", response_model=list[FamilyEventResponseExtended])
async def list_reunions(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyEventResponseExtended]:
    svc = EventsService(db)
    events = await svc.list_events(family_id)
    reunions = [e for e in events if e.is_reunion]
    return [FamilyEventResponseExtended.model_validate(e) for e in reunions]
