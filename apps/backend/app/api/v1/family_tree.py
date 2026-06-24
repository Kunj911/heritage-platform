from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.schemas.family_tree import (
    PersonCreate, PersonUpdate, PersonResponse,
    PersonDetailResponse, RelationshipCreate, RelationshipResponse,
    MarriageCreate, MarriageUpdate, MarriageResponse,
    FamilyTreeData, InferredRelationship, RelationshipResultResponse,
    FamilyBranchCreate, FamilyBranchResponse,
)
from app.schemas.viewer import (
    RelationshipPathResponse,
    RelationshipFiltersResponse,
    RelationshipDrawerResponse,
)
from app.services.family_tree_service import FamilyTreeService
from app.services.viewer_relationships import ViewerRelationshipService
from app.api.dependencies import require_permission, get_current_user
from app.models.auth import User
from app.models.family_branch import FamilyBranch

router = APIRouter(tags=["Family Tree"])


# ---- Persons ----

@router.post(
    "/families/{family_id}/persons",
    response_model=PersonResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_person(
    family_id: UUID,
    payload: PersonCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> PersonResponse:
    service = FamilyTreeService(db)
    person = await service.create_person(family_id, payload)
    return PersonResponse.model_validate(person)


@router.get(
    "/families/{family_id}/persons",
    response_model=list[PersonResponse],
)
async def list_persons(
    family_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    relationship_category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[PersonResponse]:
    service = FamilyTreeService(db)
    persons = await service.list_persons(family_id)
    generations = await service.get_computed_generations(family_id)

    from app.models.person_trait import PersonTrait
    from sqlalchemy import select
    trait_result = await db.execute(
        select(PersonTrait).where(
            PersonTrait.trait_type == "family_branch",
            PersonTrait.person_id.in_([p.id for p in persons]),
        )
    )
    branch_map: dict[UUID, str] = {
        t.person_id: t.trait_value for t in trait_result.scalars().all()
    }

    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)

    results = []
    for p in persons:
        base = PersonResponse.model_validate(p).model_dump(exclude={"generation_level", "branch_name", "relationship_to_viewer", "relationship_type"})
        pr = PersonResponse(
            **base,
            generation_level=generations.get(p.id),
            branch_name=branch_map.get(p.id),
        )
        if viewer_person and p.id != viewer_person.id:
            rel = await viewer_svc.get_relationship(viewer_person.id, p.id, family_id)
            if rel:
                pr.relationship_to_viewer = rel.get("relationship")
                pr.relationship_type = rel.get("relationship_type")
        elif viewer_person and p.id == viewer_person.id:
            pr.relationship_to_viewer = "Self"
            pr.relationship_type = "self"
        results.append(pr)

    if relationship_category and viewer_person:
        from app.services.viewer_relationships import RELATIONSHIP_CATEGORIES
        cat_types = set()
        for cat in RELATIONSHIP_CATEGORIES:
            if cat["name"] == relationship_category:
                cat_types = set(cat["types"])
                break
        if cat_types:
            results = [r for r in results if r.relationship_type in cat_types]

    offset_val = (page - 1) * size
    paginated = results[offset_val:offset_val + size]
    return paginated


@router.get(
    "/persons/{person_id}",
    response_model=PersonDetailResponse,
)
async def get_person(
    person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> PersonDetailResponse:
    service = FamilyTreeService(db)
    detail = await service.get_person_detail(person_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Person not found")
    gen = await service.get_generation_for_person(person_id, detail.family_id)
    detail.generation_level = gen
    return detail


@router.patch(
    "/persons/{person_id}",
    response_model=PersonResponse,
)
async def update_person(
    person_id: UUID,
    payload: PersonUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> PersonResponse:
    service = FamilyTreeService(db)
    person = await service.update_person(person_id, payload)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return PersonResponse.model_validate(person)


@router.delete(
    "/persons/{person_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_person(
    person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = FamilyTreeService(db)
    deleted = await service.delete_person(person_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Person not found")


# ---- Relationships (parent-child) ----

@router.post(
    "/relationships",
    response_model=RelationshipResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_relationship(
    payload: RelationshipCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> RelationshipResponse:
    service = FamilyTreeService(db)
    rel = await service.create_relationship(payload)
    return RelationshipResponse.model_validate(rel)


@router.delete(
    "/relationships/{relationship_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_relationship(
    relationship_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = FamilyTreeService(db)
    deleted = await service.delete_relationship(relationship_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Relationship not found")


# ---- Marriages ----

@router.post(
    "/marriages",
    response_model=MarriageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_marriage(
    payload: MarriageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> MarriageResponse:
    service = FamilyTreeService(db)
    marriage = await service.create_marriage(payload)
    return MarriageResponse.model_validate(marriage)


@router.patch(
    "/marriages/{marriage_id}",
    response_model=MarriageResponse,
)
async def update_marriage(
    marriage_id: UUID,
    payload: MarriageUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> MarriageResponse:
    service = FamilyTreeService(db)
    marriage = await service.update_marriage(marriage_id, payload)
    if not marriage:
        raise HTTPException(status_code=404, detail="Marriage not found")
    return MarriageResponse.model_validate(marriage)


@router.delete(
    "/marriages/{marriage_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_marriage(
    marriage_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = FamilyTreeService(db)
    deleted = await service.delete_marriage(marriage_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Marriage not found")


# ---- Full tree ----

@router.get(
    "/families/{family_id}/tree",
    response_model=FamilyTreeData,
)
async def get_family_tree(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> FamilyTreeData:
    service = FamilyTreeService(db)
    return await service.get_family_tree(family_id)


# ---- Relationship inference ----

@router.get(
    "/families/{family_id}/infer-relationships/{person_id}",
    response_model=list[InferredRelationship],
)
async def infer_relationships(
    family_id: UUID,
    person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[InferredRelationship]:
    service = FamilyTreeService(db)
    return await service.infer_relationships(family_id, person_id)


# ---- Viewer-centric relationship endpoints ----
# Always compute relationships relative to the authenticated user,
# never relative to an arbitrary selected person.

@router.get(
    "/families/{family_id}/relationships/viewer",
    response_model=list[InferredRelationship],
)
async def infer_relationships_as_viewer(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[InferredRelationship]:
    """Infer relationships from the authenticated user (viewer) to all others."""
    service = FamilyTreeService(db)
    viewer_person = await service.get_person_by_user_id(current_user.id)
    if not viewer_person:
        raise HTTPException(
            status_code=404,
            detail="No person record linked to the authenticated user",
        )
    return await service.infer_relationships(family_id, viewer_person.id)


# ---- Viewer Relationship Filters ----
# NOTE: Must be defined BEFORE the {target_person_id} route to avoid UUID match conflict

@router.get(
    "/families/{family_id}/relationships/viewer/filters",
    response_model=RelationshipFiltersResponse,
)
async def get_relationship_filters(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> RelationshipFiltersResponse:
    """Get dynamically generated relationship filters based on viewer's position."""
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    if not viewer_person:
        raise HTTPException(status_code=404, detail="No person record linked to the authenticated user")
    filters = await viewer_svc.get_relationship_filters(viewer_person.id, family_id)
    return RelationshipFiltersResponse(relationship_filters=filters)


# ---- Viewer Relationship Inference (single target) ----
# NOTE: Must be defined AFTER static sub-routes (filters, etc.)

@router.get(
    "/families/{family_id}/relationships/viewer/{target_person_id}",
    response_model=InferredRelationship,
)
async def get_relationship_to_viewer(
    family_id: UUID,
    target_person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> InferredRelationship:
    """Get the relationship from the authenticated user (viewer) to a specific person."""
    service = FamilyTreeService(db)
    viewer_person = await service.get_person_by_user_id(current_user.id)
    if not viewer_person:
        raise HTTPException(
            status_code=404,
            detail="No person record linked to the authenticated user",
        )
    result = await service.get_relationship_to_viewer(
        viewer_person.id, target_person_id, family_id
    )
    if not result:
        raise HTTPException(status_code=404, detail="Person not found in this family")
    return result


# ---- Viewer Relationship Path ----

@router.get(
    "/families/{family_id}/relationships/viewer/{target_person_id}/path",
    response_model=RelationshipPathResponse,
)
async def get_relationship_path_to_viewer(
    family_id: UUID,
    target_person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> RelationshipPathResponse:
    """Get the relationship path from viewer to target person."""
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    if not viewer_person:
        raise HTTPException(status_code=404, detail="No person record linked to the authenticated user")
    result = await viewer_svc.get_relationship_path(viewer_person.id, target_person_id, family_id)
    if not result:
        raise HTTPException(status_code=404, detail="Person not found")
    return result


# ---- Viewer Relationship Drawer ----

@router.get(
    "/families/{family_id}/relationships/viewer/{target_person_id}/drawer",
    response_model=RelationshipDrawerResponse,
)
async def get_relationship_drawer(
    family_id: UUID,
    target_person_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> RelationshipDrawerResponse:
    """Get full relationship drawer for a target person (path, content counts, etc.)."""
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, family_id)
    if not viewer_person:
        raise HTTPException(status_code=404, detail="No person record linked to the authenticated user")
    result = await viewer_svc.get_relationship_drawer(viewer_person.id, target_person_id, family_id)
    if not result:
        raise HTTPException(status_code=404, detail="Person not found")
    return result


# ---- New: Relationship between two specific persons ----

@router.get(
    "/relationships/{person_a_id}/{person_b_id}",
    response_model=RelationshipResultResponse,
)
async def get_relationship_between(
    person_a_id: UUID,
    person_b_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> RelationshipResultResponse:
    service = FamilyTreeService(db)
    result = await service.get_relationship_between(person_a_id, person_b_id)
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Persons not found or not in the same family",
        )
    return result


# ---- Family Branches ----

@router.post(
    "/families/{family_id}/branches",
    response_model=FamilyBranchResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_family_branch(
    family_id: UUID,
    payload: FamilyBranchCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> FamilyBranchResponse:
    branch = FamilyBranch(family_id=family_id, branch_name=payload.branch_name)
    db.add(branch)
    await db.flush()
    return FamilyBranchResponse.model_validate(branch)


@router.get(
    "/families/{family_id}/branches",
    response_model=list[FamilyBranchResponse],
)
async def list_family_branches(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[FamilyBranchResponse]:
    from sqlalchemy import select
    result = await db.execute(
        select(FamilyBranch).where(FamilyBranch.family_id == family_id)
    )
    return [FamilyBranchResponse.model_validate(b) for b in result.scalars().all()]
