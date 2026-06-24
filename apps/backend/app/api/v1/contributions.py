from fastapi import APIRouter, Depends, status, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from uuid import UUID
from datetime import datetime
from typing import Optional, Any

from app.core.database import get_db
from app.schemas.contributions import (
    ContributionCreate,
    ContributionUpdate,
    ContributionResponse,
    ReviewCreate,
    ReviewResponse,
    VerificationCreate,
    VerificationResponse
)
from app.services.contributions import (
    CreateContributionService,
    UpdateContributionService,
    SubmitContributionService,
    ReviewContributionService,
    ApproveContributionService,
    RejectContributionService,
    RequestChangesService,
    PublishContributionService,
    ArchiveContributionService
)
from app.repositories.contributions import (
    ContributionRepository,
    ReviewRepository,
    VerificationRepository,
    ModerationRepository
)
from app.api.dependencies import require_permission, get_current_user
from app.models.auth import User
from app.models.contributions import Verification, ModerationAction
from sqlalchemy.future import select

router = APIRouter(tags=["Contributions & Moderation"])

# Create Draft
@router.post("/contributions", response_model=ContributionResponse, status_code=status.HTTP_201_CREATED)
async def create_contribution(
    payload: ContributionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.create"))
) -> ContributionResponse:
    service = CreateContributionService(db)
    contrib = await service.create_draft(payload=payload, contributor_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)

# List contributions
@router.get("/contributions", response_model=list[ContributionResponse], status_code=status.HTTP_200_OK)
async def list_contributions(
    status: Optional[str] = None,
    contributor_id: Optional[UUID] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.read"))
) -> list[ContributionResponse]:
    repo = ContributionRepository(db)
    contribs = await repo.list_contributions(
        status=status,
        contributor_id=contributor_id,
        limit=limit,
        offset=offset
    )
    return [ContributionResponse.model_validate(c) for c in contribs]

# Get contribution
@router.get("/contributions/{id}", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def get_contribution(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.read"))
) -> ContributionResponse:
    repo = ContributionRepository(db)
    contrib = await repo.get_by_id(id)
    if not contrib:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Contribution not found")
    return ContributionResponse.model_validate(contrib)

# Update Draft
@router.patch("/contributions/{id}", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def update_contribution(
    id: UUID,
    payload: ContributionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.update"))
) -> ContributionResponse:
    service = UpdateContributionService(db)
    contrib = await service.update_draft(
        contrib_id=id,
        payload=payload,
        editor_id=current_user.id,
        actor_email=current_user.email
    )
    return ContributionResponse.model_validate(contrib)

# Submit Draft
@router.post("/contributions/{id}/submit", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def submit_contribution(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.submit"))
) -> ContributionResponse:
    service = SubmitContributionService(db)
    contrib = await service.submit(contrib_id=id, actor_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)

# Approve Draft
@router.post("/contributions/{id}/approve", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def approve_contribution(
    id: UUID,
    payload: dict[str, str],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.approve"))
) -> ContributionResponse:
    service = ApproveContributionService(db)
    reason = payload.get("reason", "Approved by moderator")
    contrib = await service.approve(contrib_id=id, reason=reason, actor_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)

# Reject Draft
@router.post("/contributions/{id}/reject", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def reject_contribution(
    id: UUID,
    payload: dict[str, str],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.approve"))
) -> ContributionResponse:
    service = RejectContributionService(db)
    reason = payload.get("reason", "Rejected by moderator")
    contrib = await service.reject(contrib_id=id, reason=reason, actor_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)

# Request Changes
@router.post("/contributions/{id}/request-changes", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def request_changes(
    id: UUID,
    payload: dict[str, str],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.approve"))
) -> ContributionResponse:
    service = RequestChangesService(db)
    reason = payload.get("reason", "Changes requested by moderator")
    contrib = await service.request_changes(contrib_id=id, reason=reason, actor_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)

# Publish Approved Contribution
@router.post("/contributions/{id}/publish", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def publish_contribution(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.publish"))
) -> ContributionResponse:
    service = PublishContributionService(db)
    contrib = await service.publish(contrib_id=id, publisher_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)

# Archive Contribution
@router.post("/contributions/{id}/archive", response_model=ContributionResponse, status_code=status.HTTP_200_OK)
async def archive_contribution(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.publish"))
) -> ContributionResponse:
    service = ArchiveContributionService(db)
    contrib = await service.archive(contrib_id=id, actor_id=current_user.id, actor_email=current_user.email)
    return ContributionResponse.model_validate(contrib)


# Review submission API
@router.post("/contributions/{id}/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(
    id: UUID,
    payload: ReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.review"))
) -> ReviewResponse:
    service = ReviewContributionService(db)
    rev = await service.review(
        contrib_id=id,
        decision=payload.decision,
        comments=payload.comments,
        confidence_score=payload.confidence_score,
        reviewer_id=current_user.id,
        actor_email=current_user.email
    )
    return ReviewResponse.model_validate(rev)

# Verification submission API
@router.post("/contributions/{id}/verifications", response_model=VerificationResponse, status_code=status.HTTP_201_CREATED)
async def create_verification(
    id: UUID,
    payload: VerificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.review"))
) -> VerificationResponse:
    # 1. Save verification
    ver = Verification(
        id=uuid.uuid4(),
        contribution_id=id,
        verifier_id=current_user.id,
        verification_type=payload.verification_type,
        verification_notes=payload.verification_notes,
        verification_status=payload.verification_status
    )
    db.add(ver)
    
    # Audit log
    from app.models.auth import AuditEvent
    audit_evt = AuditEvent(
        id=uuid.uuid4(),
        actor=current_user.email,
        event="verification_completed",
        metadata_json={"contribution_id": str(id), "type": payload.verification_type, "status": payload.verification_status}
    )
    db.add(audit_evt)
    
    await db.commit()
    return VerificationResponse.model_validate(ver)


# Moderation queue endpoints
@router.get("/moderation/queue", response_model=list[ContributionResponse], status_code=status.HTTP_200_OK)
async def get_moderation_queue(
    status: Optional[str] = None,
    reviewer_id: Optional[UUID] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.review"))
) -> list[ContributionResponse]:
    repo = ContributionRepository(db)
    # The queue lists all submitted or under_review items
    contribs = await repo.list_contributions(
        status=status,
        limit=limit,
        offset=offset
    )
    return [ContributionResponse.model_validate(c) for c in contribs]

@router.get("/moderation/reviews", response_model=list[ReviewResponse], status_code=status.HTTP_200_OK)
async def get_moderation_reviews(
    contrib_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.review"))
) -> list[ReviewResponse]:
    repo = ReviewRepository(db)
    revs = await repo.list_by_contribution(contrib_id)
    return [ReviewResponse.model_validate(r) for r in revs]

@router.get("/moderation/verifications", response_model=list[VerificationResponse], status_code=status.HTTP_200_OK)
async def get_moderation_verifications(
    contrib_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("contribution.review"))
) -> list[VerificationResponse]:
    repo = VerificationRepository(db)
    vers = await repo.list_by_contribution(contrib_id)
    return [VerificationResponse.model_validate(v) for v in vers]
