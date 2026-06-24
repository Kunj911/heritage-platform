from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


class FamilyRoleCreate(BaseModel):
    family_member_id: UUID
    role: str = Field(..., max_length=50)
    branch_id: Optional[UUID] = None
    expires_at: Optional[datetime] = None


class FamilyRoleUpdate(BaseModel):
    role: Optional[str] = None
    branch_id: Optional[UUID] = None
    expires_at: Optional[datetime] = None


class FamilyRoleResponse(BaseModel):
    id: UUID
    family_id: UUID
    family_member_id: UUID
    role: str
    branch_id: Optional[UUID] = None
    assigned_by: Optional[UUID] = None
    assigned_at: datetime
    expires_at: Optional[datetime] = None
    member_name: Optional[str] = None
    branch_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Verification ----

class VerificationStatusUpdate(BaseModel):
    content_type: str = Field(..., max_length=50)
    content_id: UUID
    supporting_evidence: Optional[str] = None
    verification_notes: Optional[str] = None


class VerificationRecordResponse(BaseModel):
    id: UUID
    family_id: UUID
    content_type: str
    content_id: UUID
    status: str
    verified_by: Optional[UUID] = None
    verified_at: Optional[datetime] = None
    supporting_evidence: Optional[str] = None
    verification_notes: Optional[str] = None
    submitted_by: Optional[UUID] = None
    submitted_at: Optional[datetime] = None
    created_at: datetime
    verifier_name: Optional[str] = None
    submitter_name: Optional[str] = None
    content_title: Optional[str] = None

    class Config:
        from_attributes = True


class ReviewQueueItem(BaseModel):
    id: UUID
    content_type: str
    content_id: UUID
    status: str
    submitted_by: Optional[UUID] = None
    submitter_name: Optional[str] = None
    submitted_at: Optional[datetime] = None
    content_title: Optional[str] = None


class ReviewQueueResponse(BaseModel):
    items: list[ReviewQueueItem]
    total: int


# ---- Source Attribution ----

class SourceAttributionResponse(BaseModel):
    content_type: str
    content_id: UUID
    contributor_id: Optional[UUID] = None
    contributor_name: Optional[str] = None
    source: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    revision_count: int = 0


# ---- Revision History ----

class RevisionHistoryResponse(BaseModel):
    id: UUID
    content_type: str
    content_id: UUID
    original_version: Optional[dict] = None
    edited_version: Optional[dict] = None
    editor_id: Optional[UUID] = None
    editor_name: Optional[str] = None
    edit_reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Heritage Custodian ----

class HeritageCustodianCreate(BaseModel):
    family_member_id: UUID
    custodian_type: str = Field(..., max_length=50)
    branch_id: Optional[UUID] = None
    title: Optional[str] = None
    notes: Optional[str] = None


class HeritageCustodianUpdate(BaseModel):
    custodian_type: Optional[str] = None
    branch_id: Optional[UUID] = None
    title: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class HeritageCustodianResponse(BaseModel):
    id: UUID
    family_id: UUID
    family_member_id: UUID
    custodian_type: str
    branch_id: Optional[UUID] = None
    title: Optional[str] = None
    assigned_at: datetime
    notes: Optional[str] = None
    is_active: bool
    member_name: Optional[str] = None
    branch_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Duplicate Detection ----

class DuplicateFlagResponse(BaseModel):
    id: UUID
    family_id: UUID
    content_type: str
    primary_content_id: UUID
    duplicate_content_id: UUID
    primary_title: Optional[str] = None
    duplicate_title: Optional[str] = None
    similarity_score: Optional[float] = None
    status: str
    flagged_by: Optional[UUID] = None
    resolved_by: Optional[UUID] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    flagger_name: Optional[str] = None

    class Config:
        from_attributes = True


class DuplicateResolve(BaseModel):
    action: str = Field(..., pattern="^(merge|dismiss|keep_both)$")
    merge_into_id: Optional[UUID] = None


# ---- Family Constitution ----

class FamilyConstitutionCreate(BaseModel):
    family_values: Optional[str] = None
    family_mission: Optional[str] = None
    family_vision: Optional[str] = None
    guiding_principles: Optional[str] = None
    important_traditions: Optional[str] = None
    community_expectations: Optional[str] = None


class FamilyConstitutionResponse(BaseModel):
    id: UUID
    family_id: UUID
    family_values: Optional[str] = None
    family_mission: Optional[str] = None
    family_vision: Optional[str] = None
    guiding_principles: Optional[str] = None
    important_traditions: Optional[str] = None
    community_expectations: Optional[str] = None
    created_by: Optional[UUID] = None
    updated_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Council ----

class CouncilMemberCreate(BaseModel):
    family_member_id: UUID
    council_role: str = Field(..., max_length=50)
    title: Optional[str] = None
    expires_at: Optional[datetime] = None


class CouncilMemberResponse(BaseModel):
    id: UUID
    family_id: UUID
    family_member_id: UUID
    council_role: str
    title: Optional[str] = None
    appointed_at: datetime
    expires_at: Optional[datetime] = None
    is_active: bool
    member_name: Optional[str] = None

    class Config:
        from_attributes = True


class CouncilMeetingCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    meeting_date: datetime
    notes: Optional[str] = None


class CouncilMeetingResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    meeting_date: datetime
    notes: Optional[str] = None
    decisions: Optional[list] = None
    created_by: Optional[UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CouncilDecisionCreate(BaseModel):
    meeting_id: Optional[UUID] = None
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    decision_date: datetime


class CouncilDecisionResponse(BaseModel):
    id: UUID
    family_id: UUID
    meeting_id: Optional[UUID] = None
    title: str
    description: Optional[str] = None
    decision_date: datetime
    implemented: bool
    implemented_at: Optional[datetime] = None
    created_by: Optional[UUID] = None
    created_at: datetime
    meeting_title: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Preservation Tasks ----

class PreservationTaskCreate(BaseModel):
    task_type: str = Field(..., max_length=50)
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    assigned_to: Optional[UUID] = None
    assigned_to_role: Optional[str] = None
    priority: str = "medium"
    content_type: Optional[str] = None
    content_id: Optional[UUID] = None


class PreservationTaskUpdate(BaseModel):
    assigned_to: Optional[UUID] = None
    assigned_to_role: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None


class PreservationTaskResponse(BaseModel):
    id: UUID
    family_id: UUID
    task_type: str
    title: str
    description: Optional[str] = None
    assigned_to: Optional[UUID] = None
    assigned_to_role: Optional[str] = None
    status: str
    priority: str
    created_by: Optional[UUID] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    content_type: Optional[str] = None
    content_id: Optional[UUID] = None
    assignee_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Succession Plans ----

class SuccessionPlanCreate(BaseModel):
    role_type: str = Field(..., max_length=50)
    current_holder_id: Optional[UUID] = None
    successor_id: Optional[UUID] = None
    branch_id: Optional[UUID] = None
    notes: Optional[str] = None
    effective_date: Optional[datetime] = None


class SuccessionPlanUpdate(BaseModel):
    current_holder_id: Optional[UUID] = None
    successor_id: Optional[UUID] = None
    notes: Optional[str] = None
    effective_date: Optional[datetime] = None


class SuccessionPlanResponse(BaseModel):
    id: UUID
    family_id: UUID
    role_type: str
    current_holder_id: Optional[UUID] = None
    successor_id: Optional[UUID] = None
    branch_id: Optional[UUID] = None
    notes: Optional[str] = None
    effective_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    current_holder_name: Optional[str] = None
    successor_name: Optional[str] = None
    branch_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Data Quality Alerts ----

class DataQualityAlertResponse(BaseModel):
    id: UUID
    family_id: UUID
    alert_type: str
    severity: str
    title: str
    description: Optional[str] = None
    content_type: Optional[str] = None
    content_id: Optional[UUID] = None
    resolved: bool
    resolved_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Dashboard ----

class VerificationStats(BaseModel):
    total_records: int = 0
    draft: int = 0
    submitted: int = 0
    verified: int = 0
    historical_claim: int = 0
    archived: int = 0


class PreservationHealthResponse(BaseModel):
    verified_records: int = 0
    unverified_records: int = 0
    missing_metadata_count: int = 0
    incomplete_branches: int = 0
    missing_stories: int = 0
    unarchived_photos: int = 0
    total_members: int = 0
    total_documents: int = 0
    documents_with_tags: int = 0
    members_with_bio: int = 0
    branch_compliance_pct: float = 0.0


class GovernanceDashboardResponse(BaseModel):
    pending_reviews: list[ReviewQueueItem] = []
    pending_review_count: int = 0
    verification_stats: VerificationStats = VerificationStats()
    preservation_health: PreservationHealthResponse = PreservationHealthResponse()
    outstanding_tasks: list[PreservationTaskResponse] = []
    outstanding_task_count: int = 0
    custodian_count: int = 0
    active_custodians: list[HeritageCustodianResponse] = []
    data_quality_alerts: list[DataQualityAlertResponse] = []
    data_quality_alert_count: int = 0
    duplicate_count: int = 0
    council_member_count: int = 0
    succession_plan_count: int = 0
    branch_compliance: Optional[dict[str, Any]] = None
    governance_score: float = 0.0


class ViewerGovernanceResponse(BaseModel):
    your_roles: list[FamilyRoleResponse] = []
    your_custodianships: list[HeritageCustodianResponse] = []
    your_council_memberships: list[CouncilMemberResponse] = []
    your_tasks: list[PreservationTaskResponse] = []
    your_pending_reviews: list[ReviewQueueItem] = []
    your_contributions: int = 0
    your_branch_responsibilities: list[dict[str, Any]] = []
