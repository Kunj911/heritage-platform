from fastapi import APIRouter, Depends, status, Response, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.family import FamilyStory, FamilyTradition, FamilyFestival, FamilyHeirloom, FamilyBusiness, FamilyEvent, FamilyMember, ArchiveDocument, FamilyAlbum, AlbumItem
from app.models.family_tree import Person
from app.models.auth import User
from app.schemas.heritage import (
    FamilyStoryCreate,
    FamilyStoryUpdate,
    FamilyStoryResponse,
    FamilyTraditionCreate,
    FamilyTraditionUpdate,
    FamilyTraditionResponse,
    FamilyFestivalCreate,
    FamilyFestivalUpdate,
    FamilyFestivalResponse,
    FamilyHeirloomCreate,
    FamilyHeirloomUpdate,
    FamilyHeirloomResponse,
    FamilyBusinessCreate,
    FamilyBusinessUpdate,
    FamilyBusinessResponse,
    FamilyEventCreate,
    FamilyEventUpdate,
    FamilyEventResponse,
    HeritageDashboardResponse,
    HeritageTimelineResponse,
    MemberContributionsResponse,
    ArchiveDocumentCreate,
    ArchiveDocumentUpdate,
    ArchiveDocumentResponse,
    FamilyAlbumCreate,
    FamilyAlbumUpdate,
    FamilyAlbumResponse,
    AlbumItemCreate,
    AlbumItemResponse,
)
from app.services.heritage import (
    GetFamilyStoriesService,
    CreateFamilyStoryService,
    UpdateFamilyStoryService,
    DeleteFamilyStoryService,
    GetFamilyTraditionsService,
    CreateFamilyTraditionService,
    UpdateFamilyTraditionService,
    DeleteFamilyTraditionService,
    FamilyFestivalService,
    FamilyHeirloomService,
    FamilyBusinessService,
    FamilyEventService,
    HeritageSearchService,
    HeritageDashboardService,
    MemberContributionsService,
    ArchiveDocumentService,
    FamilyAlbumService,
    enrich_story_with_relationship,
)
from app.api.dependencies import require_permission, get_current_user
from app.services.viewer_relationships import ViewerRelationshipService

router = APIRouter(tags=["Heritage"])


# ============================================================
# Stories
# ============================================================

@router.post("/families/{family_id}/stories", response_model=FamilyStoryResponse, status_code=status.HTTP_201_CREATED)
async def create_story(
    family_id: UUID,
    payload: FamilyStoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyStoryResponse:
    service = CreateFamilyStoryService(db)
    story = await service.create_story(family_id, payload, actor=current_user.email)
    return FamilyStoryResponse.model_validate(story)


@router.get("/families/{family_id}/stories", response_model=list[FamilyStoryResponse])
async def list_stories(
    family_id: UUID,
    story_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyStoryResponse]:
    service = GetFamilyStoriesService(db)
    stories = await service.get_stories(family_id, story_type=story_type)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    results = []
    for s in stories:
        enriched = await enrich_story_with_relationship(s, family_id, viewer_person, db)
        results.append(FamilyStoryResponse(**enriched))
    return results


@router.get("/families/{family_id}/stories/featured", response_model=list[FamilyStoryResponse])
async def list_featured_stories(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyStoryResponse]:
    service = GetFamilyStoriesService(db)
    stories = await service.get_featured_stories(family_id)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    results = []
    for s in stories:
        enriched = await enrich_story_with_relationship(s, family_id, viewer_person, db)
        results.append(FamilyStoryResponse(**enriched))
    return results


@router.get("/families/{family_id}/stories/types", response_model=list[str])
async def list_story_types(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[str]:
    service = GetFamilyStoriesService(db)
    return await service.get_story_types(family_id)


@router.get("/families/{family_id}/stories/search", response_model=list[FamilyStoryResponse])
async def search_stories(
    family_id: UUID,
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyStoryResponse]:
    service = GetFamilyStoriesService(db)
    stories = await service.search_stories(family_id, q)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    results = []
    for s in stories:
        enriched = await enrich_story_with_relationship(s, family_id, viewer_person, db)
        results.append(FamilyStoryResponse(**enriched))
    return results


@router.get("/stories/{story_id}", response_model=FamilyStoryResponse)
async def get_story(
    story_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyStoryResponse:
    service = GetFamilyStoriesService(db)
    story = await service.get_story(story_id)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, story.family_id)
    enriched = await enrich_story_with_relationship(story, story.family_id, viewer_person, db)
    return FamilyStoryResponse(**enriched)


@router.put("/stories/{story_id}", response_model=FamilyStoryResponse)
async def update_story(
    story_id: UUID,
    payload: FamilyStoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyStoryResponse:
    service = UpdateFamilyStoryService(db)
    story = await service.update_story(story_id, payload)
    return FamilyStoryResponse.model_validate(story)


@router.delete("/stories/{story_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_story(
    story_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = DeleteFamilyStoryService(db)
    await service.delete_story(story_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Traditions
# ============================================================

@router.post("/families/{family_id}/traditions", response_model=FamilyTraditionResponse, status_code=status.HTTP_201_CREATED)
async def create_tradition(
    family_id: UUID,
    payload: FamilyTraditionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyTraditionResponse:
    service = CreateFamilyTraditionService(db)
    tradition = await service.create_tradition(family_id, payload, actor=current_user.email)
    return FamilyTraditionResponse.model_validate(tradition)


@router.get("/families/{family_id}/traditions", response_model=list[FamilyTraditionResponse])
async def list_traditions(
    family_id: UUID,
    category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyTraditionResponse]:
    service = GetFamilyTraditionsService(db)
    traditions = await service.get_traditions(family_id, category=category)
    return [FamilyTraditionResponse.model_validate(t) for t in traditions]


@router.get("/traditions/{tradition_id}", response_model=FamilyTraditionResponse)
async def get_tradition(
    tradition_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyTraditionResponse:
    service = GetFamilyTraditionsService(db)
    tradition = await service.get_tradition(tradition_id)
    return FamilyTraditionResponse.model_validate(tradition)


@router.put("/traditions/{tradition_id}", response_model=FamilyTraditionResponse)
async def update_tradition(
    tradition_id: UUID,
    payload: FamilyTraditionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyTraditionResponse:
    service = UpdateFamilyTraditionService(db)
    tradition = await service.update_tradition(tradition_id, payload)
    return FamilyTraditionResponse.model_validate(tradition)


@router.delete("/traditions/{tradition_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tradition(
    tradition_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = DeleteFamilyTraditionService(db)
    await service.delete_tradition(tradition_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Festivals
# ============================================================

@router.post("/families/{family_id}/festivals", response_model=FamilyFestivalResponse, status_code=status.HTTP_201_CREATED)
async def create_festival(
    family_id: UUID,
    payload: FamilyFestivalCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyFestivalResponse:
    service = FamilyFestivalService(db)
    festival = await service.create_festival(family_id, payload, actor=current_user.email)
    return FamilyFestivalResponse.model_validate(festival)


@router.get("/families/{family_id}/festivals", response_model=list[FamilyFestivalResponse])
async def list_festivals(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyFestivalResponse]:
    service = FamilyFestivalService(db)
    festivals = await service.list_festivals(family_id)
    return [FamilyFestivalResponse.model_validate(f) for f in festivals]


@router.get("/festivals/{festival_id}", response_model=FamilyFestivalResponse)
async def get_festival(
    festival_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyFestivalResponse:
    service = FamilyFestivalService(db)
    festival = await service.get_festival(festival_id)
    return FamilyFestivalResponse.model_validate(festival)


@router.put("/festivals/{festival_id}", response_model=FamilyFestivalResponse)
async def update_festival(
    festival_id: UUID,
    payload: FamilyFestivalUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyFestivalResponse:
    service = FamilyFestivalService(db)
    festival = await service.update_festival(festival_id, payload)
    return FamilyFestivalResponse.model_validate(festival)


@router.delete("/festivals/{festival_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_festival(
    festival_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyFestivalService(db)
    await service.delete_festival(festival_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Heirlooms
# ============================================================

@router.post("/families/{family_id}/heirlooms", response_model=FamilyHeirloomResponse, status_code=status.HTTP_201_CREATED)
async def create_heirloom(
    family_id: UUID,
    payload: FamilyHeirloomCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyHeirloomResponse:
    service = FamilyHeirloomService(db)
    heirloom = await service.create_heirloom(family_id, payload, actor=current_user.email)
    return FamilyHeirloomResponse.model_validate(heirloom)


@router.get("/families/{family_id}/heirlooms", response_model=list[FamilyHeirloomResponse])
async def list_heirlooms(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyHeirloomResponse]:
    service = FamilyHeirloomService(db)
    heirlooms = await service.list_heirlooms(family_id)
    return [FamilyHeirloomResponse.model_validate(h) for h in heirlooms]


@router.get("/heirlooms/{heirloom_id}", response_model=FamilyHeirloomResponse)
async def get_heirloom(
    heirloom_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyHeirloomResponse:
    service = FamilyHeirloomService(db)
    heirloom = await service.get_heirloom(heirloom_id)
    return FamilyHeirloomResponse.model_validate(heirloom)


@router.put("/heirlooms/{heirloom_id}", response_model=FamilyHeirloomResponse)
async def update_heirloom(
    heirloom_id: UUID,
    payload: FamilyHeirloomUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyHeirloomResponse:
    service = FamilyHeirloomService(db)
    heirloom = await service.update_heirloom(heirloom_id, payload)
    return FamilyHeirloomResponse.model_validate(heirloom)


@router.delete("/heirlooms/{heirloom_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_heirloom(
    heirloom_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyHeirloomService(db)
    await service.delete_heirloom(heirloom_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Businesses
# ============================================================

@router.post("/families/{family_id}/businesses", response_model=FamilyBusinessResponse, status_code=status.HTTP_201_CREATED)
async def create_business(
    family_id: UUID,
    payload: FamilyBusinessCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyBusinessResponse:
    service = FamilyBusinessService(db)
    business = await service.create_business(family_id, payload, actor=current_user.email)
    return FamilyBusinessResponse.model_validate(business)


@router.get("/families/{family_id}/businesses", response_model=list[FamilyBusinessResponse])
async def list_businesses(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyBusinessResponse]:
    service = FamilyBusinessService(db)
    businesses = await service.list_businesses(family_id)
    return [FamilyBusinessResponse.model_validate(b) for b in businesses]


@router.get("/businesses/{business_id}", response_model=FamilyBusinessResponse)
async def get_business(
    business_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyBusinessResponse:
    service = FamilyBusinessService(db)
    business = await service.get_business(business_id)
    return FamilyBusinessResponse.model_validate(business)


@router.put("/businesses/{business_id}", response_model=FamilyBusinessResponse)
async def update_business(
    business_id: UUID,
    payload: FamilyBusinessUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyBusinessResponse:
    service = FamilyBusinessService(db)
    business = await service.update_business(business_id, payload)
    return FamilyBusinessResponse.model_validate(business)


@router.delete("/businesses/{business_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_business(
    business_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyBusinessService(db)
    await service.delete_business(business_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Events (Timeline)
# ============================================================

@router.post("/families/{family_id}/events", response_model=FamilyEventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    family_id: UUID,
    payload: FamilyEventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyEventResponse:
    service = FamilyEventService(db)
    event = await service.create_event(family_id, payload, actor=current_user.email)
    return FamilyEventResponse.model_validate(event)


@router.get("/families/{family_id}/events", response_model=list[FamilyEventResponse])
async def list_events(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyEventResponse]:
    service = FamilyEventService(db)
    events = await service.list_events(family_id)
    return [FamilyEventResponse.model_validate(e) for e in events]


@router.get("/families/{family_id}/timeline", response_model=HeritageTimelineResponse)
async def get_family_timeline(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> HeritageTimelineResponse:
    service = FamilyEventService(db)
    events = await service.list_events(family_id)
    return HeritageTimelineResponse(events=[FamilyEventResponse.model_validate(e) for e in events])


@router.get("/events/{event_id}", response_model=FamilyEventResponse)
async def get_event(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyEventResponse:
    service = FamilyEventService(db)
    event = await service.get_event(event_id)
    return FamilyEventResponse.model_validate(event)


@router.put("/events/{event_id}", response_model=FamilyEventResponse)
async def update_event(
    event_id: UUID,
    payload: FamilyEventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyEventResponse:
    service = FamilyEventService(db)
    event = await service.update_event(event_id, payload)
    return FamilyEventResponse.model_validate(event)


@router.delete("/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyEventService(db)
    await service.delete_event(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# Heritage Search
# ============================================================

@router.get("/families/{family_id}/heritage/search")
async def heritage_search(
    family_id: UUID,
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = HeritageSearchService(db)
    results = await service.search_all(family_id, q)
    return results


# ============================================================
# Heritage Dashboard
# ============================================================

@router.get("/families/{family_id}/heritage/dashboard", response_model=HeritageDashboardResponse)
async def heritage_dashboard(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> HeritageDashboardResponse:
    service = HeritageDashboardService(db)
    data = await service.get_dashboard(family_id)
    return HeritageDashboardResponse(**data)


# ============================================================
# Member Contributions
# ============================================================

@router.get("/families/{family_id}/contributions", response_model=list[MemberContributionsResponse])
async def member_contributions(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[MemberContributionsResponse]:
    service = MemberContributionsService(db)
    contributions = await service.get_contributions(family_id)
    return [MemberContributionsResponse(**c) for c in contributions]


# ============================================================
# Archive Documents
# ============================================================

@router.post("/families/{family_id}/archive", response_model=ArchiveDocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_archive_document(
    family_id: UUID,
    payload: ArchiveDocumentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> ArchiveDocumentResponse:
    service = ArchiveDocumentService(db)
    doc = await service.create_document(family_id, payload, actor=current_user.email)
    return ArchiveDocumentResponse.model_validate(doc)


@router.get("/families/{family_id}/archive", response_model=list[ArchiveDocumentResponse])
async def list_archive_documents(
    family_id: UUID,
    document_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[ArchiveDocumentResponse]:
    service = ArchiveDocumentService(db)
    docs = await service.list_documents(family_id, document_type=document_type)
    return [ArchiveDocumentResponse.model_validate(d) for d in docs]


@router.get("/archive/{document_id}", response_model=ArchiveDocumentResponse)
async def get_archive_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> ArchiveDocumentResponse:
    service = ArchiveDocumentService(db)
    doc = await service.get_document(document_id)
    return ArchiveDocumentResponse.model_validate(doc)


@router.put("/archive/{document_id}", response_model=ArchiveDocumentResponse)
async def update_archive_document(
    document_id: UUID,
    payload: ArchiveDocumentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> ArchiveDocumentResponse:
    service = ArchiveDocumentService(db)
    doc = await service.update_document(document_id, payload)
    return ArchiveDocumentResponse.model_validate(doc)


@router.delete("/archive/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_archive_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = ArchiveDocumentService(db)
    await service.delete_document(document_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/families/{family_id}/archive/search", response_model=list[ArchiveDocumentResponse])
async def search_archive_documents(
    family_id: UUID,
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[ArchiveDocumentResponse]:
    service = ArchiveDocumentService(db)
    docs = await service.search_documents(family_id, q)
    return [ArchiveDocumentResponse.model_validate(d) for d in docs]


# ============================================================
# Albums
# ============================================================

@router.post("/families/{family_id}/albums", response_model=FamilyAlbumResponse, status_code=status.HTTP_201_CREATED)
async def create_album(
    family_id: UUID,
    payload: FamilyAlbumCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyAlbumResponse:
    service = FamilyAlbumService(db)
    album = await service.create_album(family_id, payload, actor=current_user.email)
    return FamilyAlbumResponse.model_validate(album)


@router.get("/families/{family_id}/albums", response_model=list[FamilyAlbumResponse])
async def list_albums(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyAlbumResponse]:
    service = FamilyAlbumService(db)
    albums = await service.list_albums(family_id)
    return [FamilyAlbumResponse.model_validate(a) for a in albums]


@router.get("/albums/{album_id}", response_model=FamilyAlbumResponse)
async def get_album(
    album_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyAlbumResponse:
    service = FamilyAlbumService(db)
    album = await service.get_album(album_id)
    return FamilyAlbumResponse.model_validate(album)


@router.put("/albums/{album_id}", response_model=FamilyAlbumResponse)
async def update_album(
    album_id: UUID,
    payload: FamilyAlbumUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyAlbumResponse:
    service = FamilyAlbumService(db)
    album = await service.update_album(album_id, payload)
    return FamilyAlbumResponse.model_validate(album)


@router.delete("/albums/{album_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_album(
    album_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyAlbumService(db)
    await service.delete_album(album_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/albums/{album_id}/items", response_model=AlbumItemResponse, status_code=status.HTTP_201_CREATED)
async def add_album_item(
    album_id: UUID,
    payload: AlbumItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> AlbumItemResponse:
    service = FamilyAlbumService(db)
    item = await service.add_item(album_id, payload)
    return AlbumItemResponse.model_validate(item)


@router.delete("/albums/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_album_item(
    item_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> Response:
    service = FamilyAlbumService(db)
    await service.remove_item(item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
