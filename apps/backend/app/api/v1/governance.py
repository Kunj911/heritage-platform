from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.auth import User
from app.models.family import FamilyMember
from app.schemas.governance import (
    FamilyRoleCreate, FamilyRoleUpdate, FamilyRoleResponse,
    VerificationStatusUpdate, VerificationRecordResponse,
    ReviewQueueResponse, ReviewQueueItem,
    SourceAttributionResponse,
    RevisionHistoryResponse,
    HeritageCustodianCreate, HeritageCustodianUpdate, HeritageCustodianResponse,
    DuplicateFlagResponse, DuplicateResolve,
    FamilyConstitutionCreate, FamilyConstitutionResponse,
    CouncilMemberCreate, CouncilMemberResponse,
    CouncilMeetingCreate, CouncilMeetingResponse,
    CouncilDecisionCreate, CouncilDecisionResponse,
    PreservationTaskCreate, PreservationTaskUpdate, PreservationTaskResponse,
    SuccessionPlanCreate, SuccessionPlanUpdate, SuccessionPlanResponse,
    DataQualityAlertResponse,
    GovernanceDashboardResponse,
    ViewerGovernanceResponse,
    PreservationHealthResponse,
)
from app.services.governance import GovernanceService, MemberApprovalService
from app.api.dependencies import require_permission, get_current_user
from sqlalchemy import select

router = APIRouter(tags=["Governance"])


# ---- Feature 1: Family Role System ----

@router.get("/families/{family_id}/governance/roles", response_model=list[FamilyRoleResponse])
async def get_family_roles(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_family_roles(family_id)


@router.post("/families/{family_id}/governance/roles", response_model=FamilyRoleResponse, status_code=status.HTTP_201_CREATED)
async def assign_family_role(
    family_id: UUID,
    payload: FamilyRoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.assign_family_role(family_id, payload, actor=current_user.email)


@router.put("/families/{family_id}/governance/roles/{role_id}", response_model=FamilyRoleResponse)
async def update_family_role(
    family_id: UUID,
    role_id: UUID,
    payload: FamilyRoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.update_family_role(role_id, payload)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Family role not found")
    return result


@router.delete("/families/{family_id}/governance/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_family_role(
    family_id: UUID,
    role_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = GovernanceService(db)
    if not await service.remove_family_role(role_id):
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Family role not found")


# ---- Feature 2 & 3: Verification Workflow ----

@router.get("/families/{family_id}/governance/verification/{content_type}/{content_id}", response_model=VerificationRecordResponse)
async def get_verification_status(
    family_id: UUID,
    content_type: str,
    content_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    result = await service.get_verification_status(family_id, content_type, content_id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Verification record not found")
    return result


@router.post("/families/{family_id}/governance/verification/submit", response_model=VerificationRecordResponse)
async def submit_for_review(
    family_id: UUID,
    payload: VerificationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.submit_for_review(family_id, payload.content_type, payload.content_id, current_user.id)


@router.post("/families/{family_id}/governance/verification/verify", response_model=VerificationRecordResponse)
async def verify_content(
    family_id: UUID,
    payload: VerificationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.verify_content(family_id, payload, current_user.id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Content not found")
    return result


@router.post("/families/{family_id}/governance/verification/archive", response_model=VerificationRecordResponse)
async def archive_content(
    family_id: UUID,
    payload: VerificationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.archive_content(family_id, payload, current_user.id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Content not found")
    return result


@router.post("/families/{family_id}/governance/verification/historical-claim", response_model=VerificationRecordResponse)
async def mark_historical_claim(
    family_id: UUID,
    payload: VerificationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.mark_historical_claim(family_id, payload, current_user.id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Content not found")
    return result


# ---- Feature 4: Source Attribution ----

@router.get("/families/{family_id}/governance/attribution/{content_type}/{content_id}", response_model=SourceAttributionResponse)
async def get_source_attribution(
    family_id: UUID,
    content_type: str,
    content_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    result = await service.get_source_attribution(family_id, content_type, content_id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Content not found")
    return result


# ---- Feature 5: Review Queue ----

@router.get("/families/{family_id}/governance/review-queue", response_model=list[ReviewQueueItem])
async def get_review_queue(
    family_id: UUID,
    content_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_review_queue(family_id, content_type)


@router.get("/families/{family_id}/governance/review-queue/counts")
async def get_review_queue_counts(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    return await service.get_review_queue_counts(family_id)


# ---- Feature 6: Revision History ----

@router.get("/families/{family_id}/governance/revisions/{content_type}/{content_id}", response_model=list[RevisionHistoryResponse])
async def get_revision_history(
    family_id: UUID,
    content_type: str,
    content_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_revision_history(family_id, content_type, content_id)


# ---- Feature 7: Duplicate Detection ----

@router.get("/families/{family_id}/governance/duplicates", response_model=list[DuplicateFlagResponse])
async def get_duplicate_flags(
    family_id: UUID,
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_duplicate_flags(family_id, status)


@router.post("/families/{family_id}/governance/duplicates/detect", response_model=list[DuplicateFlagResponse])
async def detect_duplicates(
    family_id: UUID,
    content_type: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    results = await service.detect_duplicates(family_id, content_type)
    flagged = []
    for r in results:
        flag = await service.flag_duplicate(
            family_id, r["content_type"],
            r["primary_content_id"], r["duplicate_content_id"],
            current_user.id,
        )
        flagged.append(flag)
    return flagged


@router.post("/families/{family_id}/governance/duplicates/{flag_id}/resolve", response_model=DuplicateFlagResponse)
async def resolve_duplicate(
    family_id: UUID,
    flag_id: UUID,
    payload: DuplicateResolve,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.resolve_duplicate(flag_id, payload, current_user.id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Duplicate flag not found")
    return result


# ---- Feature 8: Heritage Custodianship ----

@router.get("/families/{family_id}/governance/custodians", response_model=list[HeritageCustodianResponse])
async def get_custodians(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_custodians(family_id)


@router.post("/families/{family_id}/governance/custodians", response_model=HeritageCustodianResponse, status_code=status.HTTP_201_CREATED)
async def assign_custodian(
    family_id: UUID,
    payload: HeritageCustodianCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.assign_custodian(family_id, payload)


@router.put("/families/{family_id}/governance/custodians/{custodian_id}", response_model=HeritageCustodianResponse)
async def update_custodian(
    family_id: UUID,
    custodian_id: UUID,
    payload: HeritageCustodianUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.update_custodian(custodian_id, payload)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Custodian not found")
    return result


@router.delete("/families/{family_id}/governance/custodians/{custodian_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_custodian(
    family_id: UUID,
    custodian_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = GovernanceService(db)
    if not await service.remove_custodian(custodian_id):
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Custodian not found")


# ---- Feature 9: Preservation Health ----

@router.get("/families/{family_id}/governance/preservation-health", response_model=PreservationHealthResponse)
async def get_preservation_health(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    return await service.get_preservation_health(family_id)


# ---- Feature 10: Family Constitution ----

@router.get("/families/{family_id}/governance/constitution", response_model=FamilyConstitutionResponse)
async def get_constitution(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    result = await service.get_constitution(family_id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Constitution not found. Create one first.")
    return result


@router.post("/families/{family_id}/governance/constitution", response_model=FamilyConstitutionResponse, status_code=status.HTTP_201_CREATED)
async def create_constitution(
    family_id: UUID,
    payload: FamilyConstitutionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.create_constitution(family_id, payload, current_user.id)


@router.put("/families/{family_id}/governance/constitution", response_model=FamilyConstitutionResponse)
async def update_constitution(
    family_id: UUID,
    payload: FamilyConstitutionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.update_constitution(family_id, payload, current_user.id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Constitution not found. Create one first.")
    return result


# ---- Feature 11: Family Council ----

@router.get("/families/{family_id}/governance/council/members", response_model=list[CouncilMemberResponse])
async def get_council_members(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_council_members(family_id)


@router.post("/families/{family_id}/governance/council/members", response_model=CouncilMemberResponse, status_code=status.HTTP_201_CREATED)
async def add_council_member(
    family_id: UUID,
    payload: CouncilMemberCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.add_council_member(family_id, payload)


@router.delete("/families/{family_id}/governance/council/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_council_member(
    family_id: UUID,
    member_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = GovernanceService(db)
    if not await service.remove_council_member(member_id):
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Council member not found")


@router.get("/families/{family_id}/governance/council/meetings", response_model=list[CouncilMeetingResponse])
async def get_council_meetings(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_council_meetings(family_id)


@router.post("/families/{family_id}/governance/council/meetings", response_model=CouncilMeetingResponse, status_code=status.HTTP_201_CREATED)
async def create_council_meeting(
    family_id: UUID,
    payload: CouncilMeetingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.create_council_meeting(family_id, payload, current_user.id)


@router.get("/families/{family_id}/governance/council/decisions", response_model=list[CouncilDecisionResponse])
async def get_council_decisions(
    family_id: UUID,
    meeting_id: Optional[UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_council_decisions(family_id, meeting_id)


@router.post("/families/{family_id}/governance/council/decisions", response_model=CouncilDecisionResponse, status_code=status.HTTP_201_CREATED)
async def create_council_decision(
    family_id: UUID,
    payload: CouncilDecisionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.create_council_decision(family_id, payload, current_user.id)


@router.post("/families/{family_id}/governance/council/decisions/{decision_id}/implement", response_model=CouncilDecisionResponse)
async def implement_decision(
    family_id: UUID,
    decision_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.implement_decision(decision_id)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Decision not found")
    return result


# ---- Feature 12: Preservation Tasks ----

@router.get("/families/{family_id}/governance/tasks", response_model=list[PreservationTaskResponse])
async def get_tasks(
    family_id: UUID,
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_tasks(family_id, status)


@router.post("/families/{family_id}/governance/tasks", response_model=PreservationTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    family_id: UUID,
    payload: PreservationTaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.create_task(family_id, payload, current_user.id)


@router.put("/families/{family_id}/governance/tasks/{task_id}", response_model=PreservationTaskResponse)
async def update_task(
    family_id: UUID,
    task_id: UUID,
    payload: PreservationTaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.update_task(task_id, payload)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Task not found")
    return result


@router.post("/families/{family_id}/governance/tasks/generate", response_model=list[PreservationTaskResponse])
async def generate_tasks(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.generate_tasks(family_id, current_user.id)


# ---- Feature 13: Data Quality Monitoring ----

@router.get("/families/{family_id}/governance/data-quality", response_model=list[DataQualityAlertResponse])
async def get_data_quality_alerts(
    family_id: UUID,
    resolved: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_data_quality_alerts(family_id, resolved)


@router.post("/families/{family_id}/governance/data-quality/check", response_model=list[DataQualityAlertResponse])
async def check_data_quality(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.check_data_quality(family_id)


@router.post("/families/{family_id}/governance/data-quality/{alert_id}/resolve", status_code=status.HTTP_204_NO_CONTENT)
async def resolve_alert(
    family_id: UUID,
    alert_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> None:
    service = GovernanceService(db)
    if not await service.resolve_alert(alert_id):
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Alert not found")


# ---- Feature 14: Succession Planning ----

@router.get("/families/{family_id}/governance/succession", response_model=list[SuccessionPlanResponse])
async def get_succession_plans(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> list[dict]:
    service = GovernanceService(db)
    return await service.get_succession_plans(family_id)


@router.post("/families/{family_id}/governance/succession", response_model=SuccessionPlanResponse, status_code=status.HTTP_201_CREATED)
async def create_succession_plan(
    family_id: UUID,
    payload: SuccessionPlanCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create")),
) -> dict:
    service = GovernanceService(db)
    return await service.create_succession_plan(family_id, payload)


@router.put("/families/{family_id}/governance/succession/{plan_id}", response_model=SuccessionPlanResponse)
async def update_succession_plan(
    family_id: UUID,
    plan_id: UUID,
    payload: SuccessionPlanUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update")),
) -> dict:
    service = GovernanceService(db)
    result = await service.update_succession_plan(plan_id, payload)
    if not result:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Succession plan not found")
    return result


@router.delete("/families/{family_id}/governance/succession/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_succession_plan(
    family_id: UUID,
    plan_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete")),
) -> None:
    service = GovernanceService(db)
    if not await service.delete_succession_plan(plan_id):
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Succession plan not found")


# ---- Feature 15: Governance Dashboard ----

@router.get("/families/{family_id}/governance/dashboard", response_model=GovernanceDashboardResponse)
async def get_governance_dashboard(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    return await service.get_governance_dashboard(family_id)


# ---- Feature 16: Viewer-Centric Governance ----

@router.get("/families/{family_id}/governance/my-dashboard", response_model=ViewerGovernanceResponse)
async def get_viewer_governance(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
) -> dict:
    service = GovernanceService(db)
    return await service.get_viewer_governance(family_id, current_user.id)


# ---- Member Approval ----

@router.get("/families/{family_id}/governance/pending-members")
async def get_pending_members(
    family_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read")),
):
    service = MemberApprovalService(db)
    return await service.get_pending_members(family_id)


@router.post("/families/{family_id}/governance/members/{member_id}/approve")
async def approve_member(
    family_id: UUID,
    member_id: UUID,
    notes: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.write")),
):
    service = MemberApprovalService(db)
    return await service.approve_member(member_id, current_user.id, notes or None)


@router.post("/families/{family_id}/governance/members/{member_id}/reject")
async def reject_member(
    family_id: UUID,
    member_id: UUID,
    reason: str = "Membership request rejected",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.write")),
):
    service = MemberApprovalService(db)
    return await service.reject_member(member_id, current_user.id, reason)
