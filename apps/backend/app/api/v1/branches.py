from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.auth import User
from app.schemas.branches import (
    FamilyBranchCreate,
    FamilyBranchUpdate,
    FamilyBranchResponse,
    BranchMemberCreate,
    BranchMemberResponse,
    BranchMigrationCreate,
    BranchMigrationResponse,
    BranchAchievementCreate,
    BranchAchievementResponse,
    BranchTimelineEventCreate,
    BranchTimelineEventResponse,
    BranchMediaCreate,
    BranchMediaResponse,
    BranchDocumentCreate,
    BranchDocumentResponse,
    BranchHeritageScoreResponse,
    BranchDashboardResponse,
    BranchHierarchyNode,
    BranchInsightsResponse,
    BranchContributionsResponse,
    ViewerBranchContext,
    BranchSearchResponse,
)
from app.services.branches import (
    BranchService,
    BranchMemberService,
    BranchTimelineService,
    BranchMigrationService,
    BranchAchievementService,
    BranchMediaService,
    BranchDocumentService,
    BranchHeritageScoreService,
    BranchContributionService,
    BranchInsightsService,
    BranchDashboardService,
    ViewerBranchService,
)
from app.api.dependencies import require_permission, get_current_user

router = APIRouter(tags=["Branches"])


# ============================================================
# Branch CRUD
# ============================================================

@router.post("/families/{family_id}/branches", response_model=FamilyBranchResponse, status_code=status.HTTP_201_CREATED)
async def create_branch(
    family_id: UUID,
    payload: FamilyBranchCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyBranchResponse:
    service = BranchService(db)
    branch = await service.create_branch(family_id, payload, actor=current_user.email)
    return FamilyBranchResponse(**branch)


@router.get("/families/{family_id}/branches", response_model=list[FamilyBranchResponse])
async def list_branches(
    family_id: UUID,
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyBranchResponse]:
    service = BranchService(db)
    branches = await service.list_branches(family_id, status=status)
    return [FamilyBranchResponse(**b) for b in branches]


@router.get("/families/{family_id}/branches/{branch_id}", response_model=FamilyBranchResponse)
async def get_branch(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyBranchResponse:
    service = BranchService(db)
    branch = await service.get_branch(branch_id)
    return FamilyBranchResponse(**branch)


@router.put("/families/{family_id}/branches/{branch_id}", response_model=FamilyBranchResponse)
async def update_branch(
    family_id: UUID,
    branch_id: UUID,
    payload: FamilyBranchUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> FamilyBranchResponse:
    service = BranchService(db)
    branch = await service.update_branch(branch_id, payload)
    return FamilyBranchResponse(**branch)


@router.delete("/families/{family_id}/branches/{branch_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_branch(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchService(db)
    await service.delete_branch(branch_id)


# ============================================================
# Branch Hierarchy
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/hierarchy", response_model=BranchHierarchyNode)
async def get_branch_hierarchy(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> BranchHierarchyNode:
    service = BranchService(db)
    hierarchy = await service.get_branch_hierarchy(branch_id)
    return BranchHierarchyNode(**hierarchy)


@router.get("/families/{family_id}/branches/hierarchy", response_model=list[BranchHierarchyNode])
async def get_full_hierarchy(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchHierarchyNode]:
    service = BranchService(db)
    hierarchy = await service.get_full_hierarchy(family_id)
    return [BranchHierarchyNode(**h) for h in hierarchy]


# ============================================================
# Branch Search
# ============================================================

@router.get("/families/{family_id}/branches/search", response_model=BranchSearchResponse)
async def search_branches(
    family_id: UUID,
    query: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> BranchSearchResponse:
    service = BranchService(db)
    results = await service.search_branches(family_id, query)
    return BranchSearchResponse(
        results=[FamilyBranchResponse(**r) for r in results],
        total=len(results),
        query=query,
    )


# ============================================================
# Branch Members
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/members", response_model=list[BranchMemberResponse])
async def list_branch_members(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchMemberResponse]:
    service = BranchMemberService(db)
    members = await service.list_members(branch_id)
    return [BranchMemberResponse(**m) for m in members]


@router.post("/families/{family_id}/branches/{branch_id}/members", response_model=BranchMemberResponse, status_code=status.HTTP_201_CREATED)
async def add_branch_member(
    family_id: UUID,
    branch_id: UUID,
    payload: BranchMemberCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchMemberResponse:
    service = BranchMemberService(db)
    member = await service.add_member(branch_id, payload)
    return BranchMemberResponse(**member)


@router.delete("/families/{family_id}/branches/{branch_id}/members/{member_link_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_branch_member(
    family_id: UUID,
    branch_id: UUID,
    member_link_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchMemberService(db)
    await service.remove_member(member_link_id)


# ============================================================
# Branch Timeline
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/timeline", response_model=list[BranchTimelineEventResponse])
async def list_branch_timeline(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchTimelineEventResponse]:
    service = BranchTimelineService(db)
    events = await service.list_timeline_events(branch_id)
    return [BranchTimelineEventResponse.model_validate(e) for e in events]


@router.post("/families/{family_id}/branches/{branch_id}/timeline", response_model=BranchTimelineEventResponse, status_code=status.HTTP_201_CREATED)
async def create_branch_timeline_event(
    family_id: UUID,
    branch_id: UUID,
    payload: BranchTimelineEventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchTimelineEventResponse:
    service = BranchTimelineService(db)
    event = await service.create_timeline_event(branch_id, payload)
    return BranchTimelineEventResponse.model_validate(event)


@router.delete("/families/{family_id}/branches/{branch_id}/timeline/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_branch_timeline_event(
    family_id: UUID,
    branch_id: UUID,
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchTimelineService(db)
    await service.delete_timeline_event(event_id)


# ============================================================
# Branch Migrations
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/migrations", response_model=list[BranchMigrationResponse])
async def list_branch_migrations(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchMigrationResponse]:
    service = BranchMigrationService(db)
    migrations = await service.list_migrations(branch_id)
    return [BranchMigrationResponse.model_validate(m) for m in migrations]


@router.post("/families/{family_id}/branches/{branch_id}/migrations", response_model=BranchMigrationResponse, status_code=status.HTTP_201_CREATED)
async def create_branch_migration(
    family_id: UUID,
    branch_id: UUID,
    payload: BranchMigrationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchMigrationResponse:
    service = BranchMigrationService(db)
    migration = await service.create_migration(branch_id, payload)
    return BranchMigrationResponse.model_validate(migration)


@router.delete("/families/{family_id}/branches/{branch_id}/migrations/{migration_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_branch_migration(
    family_id: UUID,
    branch_id: UUID,
    migration_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchMigrationService(db)
    await service.delete_migration(migration_id)


# ============================================================
# Branch Achievements
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/achievements", response_model=list[BranchAchievementResponse])
async def list_branch_achievements(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchAchievementResponse]:
    service = BranchAchievementService(db)
    achievements = await service.list_achievements(branch_id)
    return [BranchAchievementResponse.model_validate(a) for a in achievements]


@router.post("/families/{family_id}/branches/{branch_id}/achievements", response_model=BranchAchievementResponse, status_code=status.HTTP_201_CREATED)
async def create_branch_achievement(
    family_id: UUID,
    branch_id: UUID,
    payload: BranchAchievementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchAchievementResponse:
    service = BranchAchievementService(db)
    achievement = await service.create_achievement(branch_id, payload)
    return BranchAchievementResponse.model_validate(achievement)


@router.delete("/families/{family_id}/branches/{branch_id}/achievements/{achievement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_branch_achievement(
    family_id: UUID,
    branch_id: UUID,
    achievement_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchAchievementService(db)
    await service.delete_achievement(achievement_id)


# ============================================================
# Branch Media
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/media", response_model=list[BranchMediaResponse])
async def list_branch_media(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchMediaResponse]:
    service = BranchMediaService(db)
    media = await service.list_media(branch_id)
    return [BranchMediaResponse.model_validate(m) for m in media]


@router.post("/families/{family_id}/branches/{branch_id}/media", response_model=BranchMediaResponse, status_code=status.HTTP_201_CREATED)
async def create_branch_media(
    family_id: UUID,
    branch_id: UUID,
    payload: BranchMediaCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchMediaResponse:
    service = BranchMediaService(db)
    media = await service.create_media(branch_id, payload, actor=current_user.email)
    return BranchMediaResponse.model_validate(media)


@router.delete("/families/{family_id}/branches/{branch_id}/media/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_branch_media(
    family_id: UUID,
    branch_id: UUID,
    media_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchMediaService(db)
    await service.delete_media(media_id)


@router.get("/families/{family_id}/branches/{branch_id}/media/summary")
async def branch_media_summary(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = BranchMediaService(db)
    return await service.get_gallery_summary(branch_id)


# ============================================================
# Branch Documents
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/documents", response_model=list[BranchDocumentResponse])
async def list_branch_documents(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[BranchDocumentResponse]:
    service = BranchDocumentService(db)
    docs = await service.list_documents(branch_id)
    return [BranchDocumentResponse.model_validate(d) for d in docs]


@router.post("/families/{family_id}/branches/{branch_id}/documents", response_model=BranchDocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_branch_document(
    family_id: UUID,
    branch_id: UUID,
    payload: BranchDocumentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> BranchDocumentResponse:
    service = BranchDocumentService(db)
    doc = await service.create_document(branch_id, payload, actor=current_user.email)
    return BranchDocumentResponse.model_validate(doc)


@router.delete("/families/{family_id}/branches/{branch_id}/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_branch_document(
    family_id: UUID,
    branch_id: UUID,
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = BranchDocumentService(db)
    await service.delete_document(document_id)


# ============================================================
# Branch Heritage Score
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/heritage-score", response_model=BranchHeritageScoreResponse)
async def get_branch_heritage_score(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> BranchHeritageScoreResponse:
    service = BranchHeritageScoreService(db)
    score = await service.get_score(branch_id)
    if not score:
        score = await service.calculate_score(branch_id)
    return BranchHeritageScoreResponse.model_validate(score)


@router.post("/families/{family_id}/branches/{branch_id}/heritage-score/calculate", response_model=BranchHeritageScoreResponse)
async def calculate_branch_heritage_score(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> BranchHeritageScoreResponse:
    service = BranchHeritageScoreService(db)
    score = await service.calculate_score(branch_id)
    return BranchHeritageScoreResponse.model_validate(score)


# ============================================================
# Branch Contributions
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/contributions", response_model=BranchContributionsResponse)
async def get_branch_contributions(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> BranchContributionsResponse:
    service = BranchContributionService(db)
    return BranchContributionsResponse(**await service.get_contributions(branch_id))


# ============================================================
# Branch Dashboard
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/dashboard", response_model=BranchDashboardResponse)
async def get_branch_dashboard(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = BranchDashboardService(db)
    return await service.get_dashboard(branch_id)


# ============================================================
# Branch Insights
# ============================================================

@router.get("/families/{family_id}/branches/insights", response_model=BranchInsightsResponse)
async def get_branch_insights(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = BranchInsightsService(db)
    return await service.get_insights(family_id)


# ============================================================
# Viewer-Centric Branch View
# ============================================================

@router.get("/families/{family_id}/branches/viewer-context", response_model=ViewerBranchContext)
async def get_viewer_branch_context(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    viewer_member_id = None
    if current_user:
        from sqlalchemy import select
        from app.models.family import FamilyMember
        result = await db.execute(
            select(FamilyMember).where(
                FamilyMember.family_id == family_id,
                FamilyMember.user_id == current_user.id,
            )
        )
        member = result.scalars().first()
        if member:
            viewer_member_id = member.id

    service = ViewerBranchService(db)
    if viewer_member_id:
        return await service.get_viewer_context(family_id, viewer_member_id)
    return {
        "your_branch": None,
        "related_branches": [],
        "nearby_branches": [],
        "ancestral_branch": None,
        "descendant_branches": [],
    }


# ============================================================
# Branch Tree View (branch-specific family tree)
# ============================================================

@router.get("/families/{family_id}/branches/{branch_id}/tree")
async def get_branch_family_tree(
    family_id: UUID,
    branch_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    from app.services.family_tree_service import FamilyTreeService
    service = BranchMemberService(db)
    members = await service.list_members(branch_id)
    member_ids = [m["member_id"] for m in members]
    tree_service = FamilyTreeService(db)
    tree_data = await tree_service.get_tree_for_members(family_id, member_ids)
    return {"branch_id": str(branch_id), "members": member_ids, "tree": tree_data}
