import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, delete, union, text, case
from sqlalchemy.orm import selectinload

from app.models.auth import AuditEvent
from app.core.exceptions import NotFoundException, ValidationException
from app.models.family import Family, FamilyMember, FamilyStory, FamilyTradition, FamilyMigration, FamilyRecipe, FamilyHeirloom, FamilyEvent, ArchiveDocument
from app.models.family_branch import FamilyBranch, BranchMember, BranchMedia
from app.models.governance import (
    FamilyMemberRole, VerificationRecord, RevisionHistory, HeritageCustodian,
    DuplicateFlag, FamilyConstitution, CouncilMember, CouncilMeeting,
    CouncilDecision, PreservationTask, SuccessionPlan, DataQualityAlert,
)
from app.schemas.governance import (
    FamilyRoleCreate, FamilyRoleUpdate,
    VerificationStatusUpdate,
    HeritageCustodianCreate, HeritageCustodianUpdate,
    DuplicateResolve,
    FamilyConstitutionCreate,
    CouncilMemberCreate, CouncilMeetingCreate, CouncilDecisionCreate,
    PreservationTaskCreate, PreservationTaskUpdate,
    SuccessionPlanCreate, SuccessionPlanUpdate,
)


CONTENT_TYPES_FOR_VERIFICATION = [
    "story", "tradition", "migration", "recipe", "event",
    "document", "heirloom", "branch_story", "branch_migration",
]

CONTENT_TYPE_MODEL_MAP = {
    "story": ("family_stories", "title"),
    "tradition": ("family_traditions", "name"),
    "migration": ("family_migrations", "migration_title"),
    "recipe": ("family_recipes", "title"),
    "event": ("family_events", "title"),
    "document": ("archive_documents", "title"),
    "heirloom": ("family_heirlooms", "name"),
    "branch_story": ("family_branches", "branch_name"),
    "branch_migration": ("branch_migrations", "from_location"),
}


class MemberApprovalService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_pending_members(self, family_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(FamilyMember)
            .where(
                FamilyMember.family_id == family_id,
                FamilyMember.verification_status == "pending",
            )
            .order_by(FamilyMember.created_at.desc())
        )
        members = result.scalars().all()
        return [
            {
                "id": str(m.id),
                "first_name": m.first_name,
                "last_name": m.last_name,
                "relationship_type": m.relationship_type,
                "birth_year": m.birth_year,
                "user_id": str(m.user_id) if m.user_id else None,
                "person_id": str(m.person_id) if m.person_id else None,
                "created_at": m.created_at.isoformat(),
            }
            for m in members
        ]

    async def approve_member(
        self, member_id: uuid.UUID, approved_by: uuid.UUID, notes: Optional[str] = None
    ) -> dict:
        result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.id == member_id)
        )
        member = result.scalars().first()
        if not member:
            raise NotFoundException("Family member not found")
        if member.verification_status != "pending":
            raise ValidationException(f"Member is already {member.verification_status}")

        member.verification_status = "verified"
        member.approved_by = approved_by
        member.approved_at = datetime.now(timezone.utc)
        if notes:
            member.verification_notes = notes

        audit = AuditEvent(
            id=uuid.uuid4(),
            actor=str(approved_by),
            event="member_approved",
            metadata_json={
                "member_id": str(member.id),
                "family_id": str(member.family_id),
                "member_name": f"{member.first_name} {member.last_name or ''}".strip(),
            },
        )
        self.db.add(audit)
        self.db.add(member)
        await self.db.commit()
        return {"status": "verified", "member_id": str(member.id)}

    async def reject_member(
        self, member_id: uuid.UUID, rejected_by: uuid.UUID, reason: str
    ) -> dict:
        result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.id == member_id)
        )
        member = result.scalars().first()
        if not member:
            raise NotFoundException("Family member not found")
        if member.verification_status != "pending":
            raise ValidationException(f"Member is already {member.verification_status}")

        member.verification_status = "rejected"
        member.approved_by = rejected_by
        member.approved_at = datetime.now(timezone.utc)
        member.verification_notes = reason

        audit = AuditEvent(
            id=uuid.uuid4(),
            actor=str(rejected_by),
            event="member_rejected",
            metadata_json={
                "member_id": str(member.id),
                "family_id": str(member.family_id),
                "member_name": f"{member.first_name} {member.last_name or ''}".strip(),
                "reason": reason,
            },
        )
        self.db.add(audit)
        self.db.add(member)
        await self.db.commit()
        return {"status": "rejected", "member_id": str(member.id)}


class GovernanceService:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ---- Helper ----

    async def _get_member_name(self, member_id: Optional[uuid.UUID]) -> Optional[str]:
        if not member_id:
            return None
        result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.id == member_id)
        )
        member = result.scalars().first()
        if member:
            return f"{member.first_name} {member.last_name or ''}".strip()
        return None

    async def _get_content_title(self, content_type: str, content_id: uuid.UUID) -> Optional[str]:
        info = CONTENT_TYPE_MODEL_MAP.get(content_type)
        if not info:
            return None
        table, title_col = info
        try:
            result = await self.db.execute(
                text(f"SELECT {title_col} FROM {table} WHERE id = :id"),
                {"id": str(content_id)},
            )
            row = result.fetchone()
            return row[0] if row else None
        except Exception:
            return None

    async def _get_family_member_id(
        self, family_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[uuid.UUID]:
        result = await self.db.execute(
            select(FamilyMember).where(
                FamilyMember.family_id == family_id,
                FamilyMember.user_id == user_id,
            )
        )
        member = result.scalars().first()
        return member.id if member else None

    # ---- Feature 1: Family Role System ----

    async def get_family_roles(self, family_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(FamilyMemberRole)
            .where(FamilyMemberRole.family_id == family_id)
            .order_by(FamilyMemberRole.created_at.desc())
        )
        roles = result.scalars().all()
        response = []
        for r in roles:
            member_name = await self._get_member_name(r.family_member_id)
            branch_name = None
            if r.branch_id:
                br = await self.db.execute(
                    select(FamilyBranch).where(FamilyBranch.id == r.branch_id)
                )
                branch = br.scalars().first()
                branch_name = branch.branch_name if branch else None
            response.append({
                "id": r.id, "family_id": r.family_id,
                "family_member_id": r.family_member_id, "role": r.role,
                "branch_id": r.branch_id, "assigned_by": r.assigned_by,
                "assigned_at": r.assigned_at, "expires_at": r.expires_at,
                "member_name": member_name, "branch_name": branch_name,
            })
        return response

    async def assign_family_role(
        self, family_id: uuid.UUID, payload: FamilyRoleCreate, actor_email: str
    ) -> dict:
        role = FamilyMemberRole(
            family_id=family_id,
            family_member_id=payload.family_member_id,
            role=payload.role,
            branch_id=payload.branch_id,
            expires_at=payload.expires_at,
        )
        self.db.add(role)
        await self.db.commit()
        await self.db.refresh(role)
        member_name = await self._get_member_name(role.family_member_id)
        return {
            "id": role.id, "family_id": role.family_id,
            "family_member_id": role.family_member_id, "role": role.role,
            "branch_id": role.branch_id, "assigned_by": role.assigned_by,
            "assigned_at": role.assigned_at, "expires_at": role.expires_at,
            "member_name": member_name, "branch_name": None,
        }

    async def update_family_role(
        self, role_id: uuid.UUID, payload: FamilyRoleUpdate
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(FamilyMemberRole).where(FamilyMemberRole.id == role_id)
        )
        role = result.scalars().first()
        if not role:
            return None
        if payload.role is not None:
            role.role = payload.role
        if payload.branch_id is not None:
            role.branch_id = payload.branch_id
        if payload.expires_at is not None:
            role.expires_at = payload.expires_at
        await self.db.commit()
        await self.db.refresh(role)
        member_name = await self._get_member_name(role.family_member_id)
        return {
            "id": role.id, "family_id": role.family_id,
            "family_member_id": role.family_member_id, "role": role.role,
            "branch_id": role.branch_id, "assigned_by": role.assigned_by,
            "assigned_at": role.assigned_at, "expires_at": role.expires_at,
            "member_name": member_name, "branch_name": None,
        }

    async def remove_family_role(self, role_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(FamilyMemberRole).where(FamilyMemberRole.id == role_id)
        )
        role = result.scalars().first()
        if not role:
            return False
        await self.db.delete(role)
        await self.db.commit()
        return True

    # ---- Feature 2 & 3: Verification Workflow ----

    async def get_verification_status(
        self, family_id: uuid.UUID, content_type: str, content_id: uuid.UUID
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(VerificationRecord).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.content_type == content_type,
                VerificationRecord.content_id == content_id,
            )
        )
        v = result.scalars().first()
        if not v:
            return None
        verifier_name = await self._get_member_name(v.verified_by)
        submitter_name = await self._get_member_name(v.submitted_by)
        content_title = await self._get_content_title(content_type, content_id)
        return {
            "id": v.id, "family_id": v.family_id,
            "content_type": v.content_type, "content_id": v.content_id,
            "status": v.status, "verified_by": v.verified_by,
            "verified_at": v.verified_at, "supporting_evidence": v.supporting_evidence,
            "verification_notes": v.verification_notes, "submitted_by": v.submitted_by,
            "submitted_at": v.submitted_at, "created_at": v.created_at,
            "verifier_name": verifier_name, "submitter_name": submitter_name,
            "content_title": content_title,
        }

    async def submit_for_review(
        self, family_id: uuid.UUID, content_type: str, content_id: uuid.UUID,
        current_user_id: uuid.UUID,
    ) -> dict:
        result = await self.db.execute(
            select(VerificationRecord).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.content_type == content_type,
                VerificationRecord.content_id == content_id,
            )
        )
        v = result.scalars().first()
        member_id = await self._get_family_member_id(family_id, current_user_id)
        if v:
            v.status = "submitted"
            v.submitted_by = member_id
            v.submitted_at = datetime.now(timezone.utc)
        else:
            v = VerificationRecord(
                family_id=family_id, content_type=content_type,
                content_id=content_id, status="submitted",
                submitted_by=member_id,
                submitted_at=datetime.now(timezone.utc),
            )
            self.db.add(v)
        await self.db.commit()
        await self.db.refresh(v)
        verifier_name = await self._get_member_name(v.verified_by)
        submitter_name = await self._get_member_name(v.submitted_by)
        content_title = await self._get_content_title(content_type, content_id)
        return {
            "id": v.id, "family_id": v.family_id,
            "content_type": v.content_type, "content_id": v.content_id,
            "status": v.status, "verified_by": v.verified_by,
            "verified_at": v.verified_at, "supporting_evidence": v.supporting_evidence,
            "verification_notes": v.verification_notes, "submitted_by": v.submitted_by,
            "submitted_at": v.submitted_at, "created_at": v.created_at,
            "verifier_name": verifier_name, "submitter_name": submitter_name,
            "content_title": content_title,
        }

    async def verify_content(
        self, family_id: uuid.UUID, payload: VerificationStatusUpdate,
        current_user_id: uuid.UUID,
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(VerificationRecord).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.content_type == payload.content_type,
                VerificationRecord.content_id == payload.content_id,
            )
        )
        v = result.scalars().first()
        member_id = await self._get_family_member_id(family_id, current_user_id)
        if v:
            v.status = "verified"
            v.verified_by = member_id
            v.verified_at = datetime.now(timezone.utc)
            if payload.supporting_evidence:
                v.supporting_evidence = payload.supporting_evidence
            if payload.verification_notes:
                v.verification_notes = payload.verification_notes
        else:
            v = VerificationRecord(
                family_id=family_id, content_type=payload.content_type,
                content_id=payload.content_id, status="verified",
                verified_by=member_id,
                verified_at=datetime.now(timezone.utc),
                supporting_evidence=payload.supporting_evidence,
                verification_notes=payload.verification_notes,
            )
            self.db.add(v)
        await self.db.commit()
        await self.db.refresh(v)
        verifier_name = await self._get_member_name(v.verified_by)
        submitter_name = await self._get_member_name(v.submitted_by)
        content_title = await self._get_content_title(payload.content_type, payload.content_id)
        return {
            "id": v.id, "family_id": v.family_id,
            "content_type": v.content_type, "content_id": v.content_id,
            "status": v.status, "verified_by": v.verified_by,
            "verified_at": v.verified_at, "supporting_evidence": v.supporting_evidence,
            "verification_notes": v.verification_notes, "submitted_by": v.submitted_by,
            "submitted_at": v.submitted_at, "created_at": v.created_at,
            "verifier_name": verifier_name, "submitter_name": submitter_name,
            "content_title": content_title,
        }

    async def archive_content(
        self, family_id: uuid.UUID, payload: VerificationStatusUpdate,
        current_user_id: uuid.UUID,
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(VerificationRecord).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.content_type == payload.content_type,
                VerificationRecord.content_id == payload.content_id,
            )
        )
        v = result.scalars().first()
        member_id = await self._get_family_member_id(family_id, current_user_id)
        if v:
            v.status = "archived"
            v.verified_by = member_id
            v.verified_at = datetime.now(timezone.utc)
            if payload.verification_notes:
                v.verification_notes = payload.verification_notes
        else:
            v = VerificationRecord(
                family_id=family_id, content_type=payload.content_type,
                content_id=payload.content_id, status="archived",
                verified_by=member_id,
                verified_at=datetime.now(timezone.utc),
                verification_notes=payload.verification_notes,
            )
            self.db.add(v)
        await self.db.commit()
        await self.db.refresh(v)
        verifier_name = await self._get_member_name(v.verified_by)
        submitter_name = await self._get_member_name(v.submitted_by)
        content_title = await self._get_content_title(payload.content_type, payload.content_id)
        return {
            "id": v.id, "family_id": v.family_id,
            "content_type": v.content_type, "content_id": v.content_id,
            "status": v.status, "verified_by": v.verified_by,
            "verified_at": v.verified_at, "supporting_evidence": v.supporting_evidence,
            "verification_notes": v.verification_notes, "submitted_by": v.submitted_by,
            "submitted_at": v.submitted_at, "created_at": v.created_at,
            "verifier_name": verifier_name, "submitter_name": submitter_name,
            "content_title": content_title,
        }

    async def mark_historical_claim(
        self, family_id: uuid.UUID, payload: VerificationStatusUpdate,
        current_user_id: uuid.UUID,
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(VerificationRecord).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.content_type == payload.content_type,
                VerificationRecord.content_id == payload.content_id,
            )
        )
        v = result.scalars().first()
        member_id = await self._get_family_member_id(family_id, current_user_id)
        if v:
            v.status = "historical_claim"
            v.verified_by = member_id
            v.verified_at = datetime.now(timezone.utc)
            if payload.supporting_evidence:
                v.supporting_evidence = payload.supporting_evidence
            if payload.verification_notes:
                v.verification_notes = payload.verification_notes
        else:
            v = VerificationRecord(
                family_id=family_id, content_type=payload.content_type,
                content_id=payload.content_id, status="historical_claim",
                verified_by=member_id,
                verified_at=datetime.now(timezone.utc),
                supporting_evidence=payload.supporting_evidence,
                verification_notes=payload.verification_notes,
            )
            self.db.add(v)
        await self.db.commit()
        await self.db.refresh(v)
        verifier_name = await self._get_member_name(v.verified_by)
        submitter_name = await self._get_member_name(v.submitted_by)
        content_title = await self._get_content_title(payload.content_type, payload.content_id)
        return {
            "id": v.id, "family_id": v.family_id,
            "content_type": v.content_type, "content_id": v.content_id,
            "status": v.status, "verified_by": v.verified_by,
            "verified_at": v.verified_at, "supporting_evidence": v.supporting_evidence,
            "verification_notes": v.verification_notes, "submitted_by": v.submitted_by,
            "submitted_at": v.submitted_at, "created_at": v.created_at,
            "verifier_name": verifier_name, "submitter_name": submitter_name,
            "content_title": content_title,
        }

    # ---- Feature 4: Source Attribution ----

    async def get_source_attribution(
        self, family_id: uuid.UUID, content_type: str, content_id: uuid.UUID
    ) -> Optional[dict]:
        info = CONTENT_TYPE_MODEL_MAP.get(content_type)
        if not info:
            return None
        table, _ = info
        result = await self.db.execute(
            text(f"SELECT created_by, created_at, updated_at FROM {table} WHERE id = :id AND family_id = :fid"),
            {"id": str(content_id), "fid": str(family_id)},
        )
        row = result.fetchone()
        if not row:
            return None
        contributor_name = None
        if row[0]:
            contributor_name = row[0]
        rev_count = await self._get_revision_count(content_type, content_id)
        return {
            "content_type": content_type,
            "content_id": content_id,
            "contributor_id": None,
            "contributor_name": contributor_name,
            "source": contributor_name,
            "created_at": row[1],
            "updated_at": row[2],
            "revision_count": rev_count,
        }

    async def _get_revision_count(self, content_type: str, content_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(RevisionHistory.id)).where(
                RevisionHistory.content_type == content_type,
                RevisionHistory.content_id == content_id,
            )
        )
        return result.scalar() or 0

    # ---- Feature 5: Review Queue ----

    async def get_review_queue(
        self, family_id: uuid.UUID, content_type: Optional[str] = None
    ) -> list[dict]:
        query = select(VerificationRecord).where(
            VerificationRecord.family_id == family_id,
            VerificationRecord.status == "submitted",
        )
        if content_type:
            query = query.where(VerificationRecord.content_type == content_type)
        query = query.order_by(VerificationRecord.submitted_at.asc().nullslast())
        result = await self.db.execute(query)
        items = result.scalars().all()
        response = []
        for item in items:
            submitter_name = await self._get_member_name(item.submitted_by)
            content_title = await self._get_content_title(item.content_type, item.content_id)
            response.append({
                "id": item.id,
                "content_type": item.content_type,
                "content_id": item.content_id,
                "status": item.status,
                "submitted_by": item.submitted_by,
                "submitter_name": submitter_name,
                "submitted_at": item.submitted_at,
                "content_title": content_title,
            })
        return response

    async def get_review_queue_counts(self, family_id: uuid.UUID) -> dict[str, int]:
        result = await self.db.execute(
            select(
                VerificationRecord.content_type,
                func.count(VerificationRecord.id),
            ).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.status == "submitted",
            ).group_by(VerificationRecord.content_type)
        )
        counts = {}
        for row in result:
            counts[row[0]] = row[1]
        return counts

    # ---- Feature 6: Revision History ----

    async def get_revision_history(
        self, family_id: uuid.UUID, content_type: str, content_id: uuid.UUID
    ) -> list[dict]:
        result = await self.db.execute(
            select(RevisionHistory).where(
                RevisionHistory.family_id == family_id,
                RevisionHistory.content_type == content_type,
                RevisionHistory.content_id == content_id,
            ).order_by(RevisionHistory.created_at.desc())
        )
        revisions = result.scalars().all()
        response = []
        for r in revisions:
            response.append({
                "id": r.id, "content_type": r.content_type,
                "content_id": r.content_id, "original_version": r.original_version,
                "edited_version": r.edited_version, "editor_id": r.editor_id,
                "editor_name": r.editor_name, "edit_reason": r.edit_reason,
                "created_at": r.created_at,
            })
        return response

    async def create_revision(
        self, family_id: uuid.UUID, content_type: str, content_id: uuid.UUID,
        original_version: dict, edited_version: dict,
        editor_id: Optional[uuid.UUID], editor_name: Optional[str],
        edit_reason: Optional[str] = None,
    ) -> dict:
        rev = RevisionHistory(
            family_id=family_id, content_type=content_type,
            content_id=content_id, original_version=original_version,
            edited_version=edited_version, editor_id=editor_id,
            editor_name=editor_name, edit_reason=edit_reason,
        )
        self.db.add(rev)
        await self.db.commit()
        await self.db.refresh(rev)
        return {
            "id": rev.id, "content_type": rev.content_type,
            "content_id": rev.content_id, "original_version": rev.original_version,
            "edited_version": rev.edited_version, "editor_id": rev.editor_id,
            "editor_name": rev.editor_name, "edit_reason": rev.edit_reason,
            "created_at": rev.created_at,
        }

    # ---- Feature 7: Duplicate Detection ----

    async def get_duplicate_flags(
        self, family_id: uuid.UUID, status: Optional[str] = None
    ) -> list[dict]:
        query = select(DuplicateFlag).where(DuplicateFlag.family_id == family_id)
        if status:
            query = query.where(DuplicateFlag.status == status)
        query = query.order_by(DuplicateFlag.created_at.desc())
        result = await self.db.execute(query)
        flags = result.scalars().all()
        response = []
        for f in flags:
            flagger_name = await self._get_member_name(f.flagged_by)
            response.append({
                "id": f.id, "family_id": f.family_id,
                "content_type": f.content_type,
                "primary_content_id": f.primary_content_id,
                "duplicate_content_id": f.duplicate_content_id,
                "primary_title": f.primary_title,
                "duplicate_title": f.duplicate_title,
                "similarity_score": f.similarity_score,
                "status": f.status, "flagged_by": f.flagged_by,
                "resolved_by": f.resolved_by, "resolved_at": f.resolved_at,
                "created_at": f.created_at,
                "flagger_name": flagger_name,
            })
        return response

    async def flag_duplicate(
        self, family_id: uuid.UUID, content_type: str,
        primary_content_id: uuid.UUID, duplicate_content_id: uuid.UUID,
        current_user_id: uuid.UUID,
    ) -> dict:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        primary_title = await self._get_content_title(content_type, primary_content_id)
        duplicate_title = await self._get_content_title(content_type, duplicate_content_id)
        flag = DuplicateFlag(
            family_id=family_id, content_type=content_type,
            primary_content_id=primary_content_id,
            duplicate_content_id=duplicate_content_id,
            primary_title=primary_title, duplicate_title=duplicate_title,
            flagged_by=member_id,
        )
        self.db.add(flag)
        await self.db.commit()
        await self.db.refresh(flag)
        flagger_name = await self._get_member_name(flag.flagged_by)
        return {
            "id": flag.id, "family_id": flag.family_id,
            "content_type": flag.content_type,
            "primary_content_id": flag.primary_content_id,
            "duplicate_content_id": flag.duplicate_content_id,
            "primary_title": flag.primary_title,
            "duplicate_title": flag.duplicate_title,
            "similarity_score": flag.similarity_score,
            "status": flag.status, "flagged_by": flag.flagged_by,
            "resolved_by": flag.resolved_by, "resolved_at": flag.resolved_at,
            "created_at": flag.created_at,
            "flagger_name": flagger_name,
        }

    async def resolve_duplicate(
        self, flag_id: uuid.UUID, payload: DuplicateResolve,
        current_user_id: uuid.UUID,
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(DuplicateFlag).where(DuplicateFlag.id == flag_id)
        )
        flag = result.scalars().first()
        if not flag:
            return None
        member_id = await self._get_family_member_id(flag.family_id, current_user_id)
        flag.status = "resolved" if payload.action in ("merge", "dismiss") else "dismissed"
        flag.resolved_by = member_id
        flag.resolved_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(flag)
        flagger_name = await self._get_member_name(flag.flagged_by)
        return {
            "id": flag.id, "family_id": flag.family_id,
            "content_type": flag.content_type,
            "primary_content_id": flag.primary_content_id,
            "duplicate_content_id": flag.duplicate_content_id,
            "primary_title": flag.primary_title,
            "duplicate_title": flag.duplicate_title,
            "similarity_score": flag.similarity_score,
            "status": flag.status, "flagged_by": flag.flagged_by,
            "resolved_by": flag.resolved_by, "resolved_at": flag.resolved_at,
            "created_at": flag.created_at,
            "flagger_name": flagger_name,
        }

    async def detect_duplicates(
        self, family_id: uuid.UUID, content_type: str
    ) -> list[dict]:
        results = []
        if content_type == "story":
            rows = await self.db.execute(
                select(FamilyStory).where(FamilyStory.family_id == family_id)
            )
            stories = rows.scalars().all()
            seen = {}
            for s in stories:
                key = s.title.lower().strip()
                if key in seen:
                    results.append({
                        "content_type": "story",
                        "primary_content_id": seen[key],
                        "duplicate_content_id": s.id,
                        "primary_title": key,
                        "duplicate_title": s.title,
                    })
                else:
                    seen[key] = s.id
        elif content_type == "tradition":
            rows = await self.db.execute(
                select(FamilyTradition).where(FamilyTradition.family_id == family_id)
            )
            traditions = rows.scalars().all()
            seen = {}
            for t in traditions:
                key = f"{t.name.lower().strip()}:{t.category}"
                if key in seen:
                    results.append({
                        "content_type": "tradition",
                        "primary_content_id": seen[key],
                        "duplicate_content_id": t.id,
                        "primary_title": t.name,
                        "duplicate_title": t.name,
                    })
                else:
                    seen[key] = t.id
        return results

    # ---- Feature 8: Heritage Custodianship ----

    async def get_custodians(self, family_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(HeritageCustodian)
            .where(HeritageCustodian.family_id == family_id)
            .order_by(HeritageCustodian.assigned_at.desc())
        )
        custodians = result.scalars().all()
        response = []
        for c in custodians:
            member_name = await self._get_member_name(c.family_member_id)
            branch_name = None
            if c.branch_id:
                br = await self.db.execute(
                    select(FamilyBranch).where(FamilyBranch.id == c.branch_id)
                )
                branch = br.scalars().first()
                branch_name = branch.branch_name if branch else None
            response.append({
                "id": c.id, "family_id": c.family_id,
                "family_member_id": c.family_member_id,
                "custodian_type": c.custodian_type,
                "branch_id": c.branch_id, "title": c.title,
                "assigned_at": c.assigned_at, "notes": c.notes,
                "is_active": c.is_active,
                "member_name": member_name, "branch_name": branch_name,
            })
        return response

    async def assign_custodian(
        self, family_id: uuid.UUID, payload: HeritageCustodianCreate
    ) -> dict:
        custodian = HeritageCustodian(
            family_id=family_id, family_member_id=payload.family_member_id,
            custodian_type=payload.custodian_type, branch_id=payload.branch_id,
            title=payload.title, notes=payload.notes,
        )
        self.db.add(custodian)
        await self.db.commit()
        await self.db.refresh(custodian)
        member_name = await self._get_member_name(custodian.family_member_id)
        return {
            "id": custodian.id, "family_id": custodian.family_id,
            "family_member_id": custodian.family_member_id,
            "custodian_type": custodian.custodian_type,
            "branch_id": custodian.branch_id, "title": custodian.title,
            "assigned_at": custodian.assigned_at, "notes": custodian.notes,
            "is_active": custodian.is_active,
            "member_name": member_name, "branch_name": None,
        }

    async def update_custodian(
        self, custodian_id: uuid.UUID, payload: HeritageCustodianUpdate
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(HeritageCustodian).where(HeritageCustodian.id == custodian_id)
        )
        c = result.scalars().first()
        if not c:
            return None
        if payload.custodian_type is not None:
            c.custodian_type = payload.custodian_type
        if payload.branch_id is not None:
            c.branch_id = payload.branch_id
        if payload.title is not None:
            c.title = payload.title
        if payload.notes is not None:
            c.notes = payload.notes
        if payload.is_active is not None:
            c.is_active = payload.is_active
        await self.db.commit()
        await self.db.refresh(c)
        member_name = await self._get_member_name(c.family_member_id)
        branch_name = None
        if c.branch_id:
            br = await self.db.execute(
                select(FamilyBranch).where(FamilyBranch.id == c.branch_id)
            )
            branch = br.scalars().first()
            branch_name = branch.branch_name if branch else None
        return {
            "id": c.id, "family_id": c.family_id,
            "family_member_id": c.family_member_id,
            "custodian_type": c.custodian_type,
            "branch_id": c.branch_id, "title": c.title,
            "assigned_at": c.assigned_at, "notes": c.notes,
            "is_active": c.is_active,
            "member_name": member_name, "branch_name": branch_name,
        }

    async def remove_custodian(self, custodian_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(HeritageCustodian).where(HeritageCustodian.id == custodian_id)
        )
        c = result.scalars().first()
        if not c:
            return False
        await self.db.delete(c)
        await self.db.commit()
        return True

    # ---- Feature 9: Preservation Health Dashboard ----

    async def get_preservation_health(self, family_id: uuid.UUID) -> dict:
        vr_result = await self.db.execute(
            select(
                func.count(VerificationRecord.id),
                func.sum(case((VerificationRecord.status == "verified", 1), else_=0)),
            ).where(VerificationRecord.family_id == family_id)
        )
        vr_row = vr_result.fetchone()
        total_verification_records = vr_row[0] or 0
        verified_count = vr_row[1] or 0
        unverified = total_verification_records - verified_count

        member_result = await self.db.execute(
            select(func.count(FamilyMember.id)).where(FamilyMember.family_id == family_id)
        )
        total_members = member_result.scalar() or 0

        member_bio_result = await self.db.execute(
            select(func.count(FamilyMember.id)).where(
                FamilyMember.family_id == family_id,
                FamilyMember.biography.isnot(None),
                FamilyMember.biography != "",
            )
        )
        members_with_bio = member_bio_result.scalar() or 0

        doc_result = await self.db.execute(
            select(func.count(ArchiveDocument.id)).where(ArchiveDocument.family_id == family_id)
        )
        total_docs = doc_result.scalar() or 0

        doc_tagged_result = await self.db.execute(
            select(func.count(ArchiveDocument.id)).where(
                ArchiveDocument.family_id == family_id,
                ArchiveDocument.tags.isnot(None),
            )
        )
        docs_with_tags = doc_tagged_result.scalar() or 0

        branch_query = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        )
        branches = branch_query.scalars().all()
        total_branches = len(branches)
        branches_with_stories = sum(1 for b in branches if b.branch_story)

        story_result = await self.db.execute(
            select(func.count(FamilyStory.id)).where(FamilyStory.family_id == family_id)
        )
        total_stories = story_result.scalar() or 0

        media_result = await self.db.execute(
            select(func.count(BranchMedia.id))
            .select_from(BranchMedia)
            .join(FamilyBranch, BranchMedia.branch_id == FamilyBranch.id)
            .where(FamilyBranch.family_id == family_id)
        )
        unarchived_photos = 0
        for b in branches:
            if b.branch_photos:
                unarchived_photos += len(b.branch_photos)

        branch_compliance_pct = 0.0
        if total_branches > 0:
            branch_compliance_pct = round((branches_with_stories / total_branches) * 100, 1)

        return {
            "verified_records": verified_count,
            "unverified_records": unverified,
            "missing_metadata_count": max(0, total_members - members_with_bio),
            "incomplete_branches": max(0, total_branches - branches_with_stories),
            "missing_stories": max(0, total_members - total_stories),
            "unarchived_photos": unarchived_photos,
            "total_members": total_members,
            "total_documents": total_docs,
            "documents_with_tags": docs_with_tags,
            "members_with_bio": members_with_bio,
            "branch_compliance_pct": branch_compliance_pct,
        }

    # ---- Feature 10: Family Constitution ----

    async def get_constitution(self, family_id: uuid.UUID) -> Optional[dict]:
        result = await self.db.execute(
            select(FamilyConstitution).where(FamilyConstitution.family_id == family_id)
        )
        c = result.scalars().first()
        if not c:
            return None
        return {
            "id": c.id, "family_id": c.family_id,
            "family_values": c.family_values, "family_mission": c.family_mission,
            "family_vision": c.family_vision,
            "guiding_principles": c.guiding_principles,
            "important_traditions": c.important_traditions,
            "community_expectations": c.community_expectations,
            "created_by": c.created_by, "updated_by": c.updated_by,
            "created_at": c.created_at, "updated_at": c.updated_at,
        }

    async def create_constitution(
        self, family_id: uuid.UUID, payload: FamilyConstitutionCreate,
        current_user_id: uuid.UUID,
    ) -> dict:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        c = FamilyConstitution(
            family_id=family_id, family_values=payload.family_values,
            family_mission=payload.family_mission,
            family_vision=payload.family_vision,
            guiding_principles=payload.guiding_principles,
            important_traditions=payload.important_traditions,
            community_expectations=payload.community_expectations,
            created_by=member_id,
        )
        self.db.add(c)
        await self.db.commit()
        await self.db.refresh(c)
        return {
            "id": c.id, "family_id": c.family_id,
            "family_values": c.family_values, "family_mission": c.family_mission,
            "family_vision": c.family_vision,
            "guiding_principles": c.guiding_principles,
            "important_traditions": c.important_traditions,
            "community_expectations": c.community_expectations,
            "created_by": c.created_by, "updated_by": c.updated_by,
            "created_at": c.created_at, "updated_at": c.updated_at,
        }

    async def update_constitution(
        self, family_id: uuid.UUID, payload: FamilyConstitutionCreate,
        current_user_id: uuid.UUID,
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(FamilyConstitution).where(FamilyConstitution.family_id == family_id)
        )
        c = result.scalars().first()
        if not c:
            return None
        member_id = await self._get_family_member_id(family_id, current_user_id)
        if payload.family_values is not None:
            c.family_values = payload.family_values
        if payload.family_mission is not None:
            c.family_mission = payload.family_mission
        if payload.family_vision is not None:
            c.family_vision = payload.family_vision
        if payload.guiding_principles is not None:
            c.guiding_principles = payload.guiding_principles
        if payload.important_traditions is not None:
            c.important_traditions = payload.important_traditions
        if payload.community_expectations is not None:
            c.community_expectations = payload.community_expectations
        c.updated_by = member_id
        await self.db.commit()
        await self.db.refresh(c)
        return {
            "id": c.id, "family_id": c.family_id,
            "family_values": c.family_values, "family_mission": c.family_mission,
            "family_vision": c.family_vision,
            "guiding_principles": c.guiding_principles,
            "important_traditions": c.important_traditions,
            "community_expectations": c.community_expectations,
            "created_by": c.created_by, "updated_by": c.updated_by,
            "created_at": c.created_at, "updated_at": c.updated_at,
        }

    # ---- Feature 11: Family Council ----

    async def get_council_members(self, family_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(CouncilMember)
            .where(CouncilMember.family_id == family_id)
            .order_by(CouncilMember.appointed_at.desc())
        )
        members = result.scalars().all()
        response = []
        for cm in members:
            member_name = await self._get_member_name(cm.family_member_id)
            response.append({
                "id": cm.id, "family_id": cm.family_id,
                "family_member_id": cm.family_member_id,
                "council_role": cm.council_role, "title": cm.title,
                "appointed_at": cm.appointed_at, "expires_at": cm.expires_at,
                "is_active": cm.is_active,
                "member_name": member_name,
            })
        return response

    async def add_council_member(
        self, family_id: uuid.UUID, payload: CouncilMemberCreate
    ) -> dict:
        cm = CouncilMember(
            family_id=family_id, family_member_id=payload.family_member_id,
            council_role=payload.council_role, title=payload.title,
            expires_at=payload.expires_at,
        )
        self.db.add(cm)
        await self.db.commit()
        await self.db.refresh(cm)
        member_name = await self._get_member_name(cm.family_member_id)
        return {
            "id": cm.id, "family_id": cm.family_id,
            "family_member_id": cm.family_member_id,
            "council_role": cm.council_role, "title": cm.title,
            "appointed_at": cm.appointed_at, "expires_at": cm.expires_at,
            "is_active": cm.is_active,
            "member_name": member_name,
        }

    async def remove_council_member(self, member_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(CouncilMember).where(CouncilMember.id == member_id)
        )
        cm = result.scalars().first()
        if not cm:
            return False
        await self.db.delete(cm)
        await self.db.commit()
        return True

    async def get_council_meetings(self, family_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(CouncilMeeting)
            .where(CouncilMeeting.family_id == family_id)
            .order_by(CouncilMeeting.meeting_date.desc())
        )
        meetings = result.scalars().all()
        return [{
            "id": m.id, "family_id": m.family_id, "title": m.title,
            "meeting_date": m.meeting_date, "notes": m.notes,
            "decisions": m.decisions, "created_by": m.created_by,
            "created_at": m.created_at,
        } for m in meetings]

    async def create_council_meeting(
        self, family_id: uuid.UUID, payload: CouncilMeetingCreate,
        current_user_id: uuid.UUID,
    ) -> dict:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        meeting = CouncilMeeting(
            family_id=family_id, title=payload.title,
            meeting_date=payload.meeting_date, notes=payload.notes,
            created_by=member_id,
        )
        self.db.add(meeting)
        await self.db.commit()
        await self.db.refresh(meeting)
        return {
            "id": meeting.id, "family_id": meeting.family_id,
            "title": meeting.title, "meeting_date": meeting.meeting_date,
            "notes": meeting.notes, "decisions": meeting.decisions,
            "created_by": meeting.created_by, "created_at": meeting.created_at,
        }

    async def get_council_decisions(
        self, family_id: uuid.UUID, meeting_id: Optional[uuid.UUID] = None
    ) -> list[dict]:
        query = select(CouncilDecision).where(CouncilDecision.family_id == family_id)
        if meeting_id:
            query = query.where(CouncilDecision.meeting_id == meeting_id)
        query = query.order_by(CouncilDecision.decision_date.desc())
        result = await self.db.execute(query)
        decisions = result.scalars().all()
        response = []
        for d in decisions:
            meeting_title = None
            if d.meeting_id:
                mtg = await self.db.execute(
                    select(CouncilMeeting).where(CouncilMeeting.id == d.meeting_id)
                )
                meeting = mtg.scalars().first()
                meeting_title = meeting.title if meeting else None
            response.append({
                "id": d.id, "family_id": d.family_id,
                "meeting_id": d.meeting_id, "title": d.title,
                "description": d.description, "decision_date": d.decision_date,
                "implemented": d.implemented, "implemented_at": d.implemented_at,
                "created_by": d.created_by, "created_at": d.created_at,
                "meeting_title": meeting_title,
            })
        return response

    async def create_council_decision(
        self, family_id: uuid.UUID, payload: CouncilDecisionCreate,
        current_user_id: uuid.UUID,
    ) -> dict:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        decision = CouncilDecision(
            family_id=family_id, meeting_id=payload.meeting_id,
            title=payload.title, description=payload.description,
            decision_date=payload.decision_date, created_by=member_id,
        )
        self.db.add(decision)
        await self.db.commit()
        await self.db.refresh(decision)
        meeting_title = None
        if decision.meeting_id:
            mtg = await self.db.execute(
                select(CouncilMeeting).where(CouncilMeeting.id == decision.meeting_id)
            )
            meeting = mtg.scalars().first()
            meeting_title = meeting.title if meeting else None
        return {
            "id": decision.id, "family_id": decision.family_id,
            "meeting_id": decision.meeting_id, "title": decision.title,
            "description": decision.description,
            "decision_date": decision.decision_date,
            "implemented": decision.implemented,
            "implemented_at": decision.implemented_at,
            "created_by": decision.created_by, "created_at": decision.created_at,
            "meeting_title": meeting_title,
        }

    async def implement_decision(self, decision_id: uuid.UUID) -> Optional[dict]:
        result = await self.db.execute(
            select(CouncilDecision).where(CouncilDecision.id == decision_id)
        )
        d = result.scalars().first()
        if not d:
            return None
        d.implemented = True
        d.implemented_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(d)
        meeting_title = None
        if d.meeting_id:
            mtg = await self.db.execute(
                select(CouncilMeeting).where(CouncilMeeting.id == d.meeting_id)
            )
            meeting = mtg.scalars().first()
            meeting_title = meeting.title if meeting else None
        return {
            "id": d.id, "family_id": d.family_id,
            "meeting_id": d.meeting_id, "title": d.title,
            "description": d.description, "decision_date": d.decision_date,
            "implemented": d.implemented, "implemented_at": d.implemented_at,
            "created_by": d.created_by, "created_at": d.created_at,
            "meeting_title": meeting_title,
        }

    # ---- Feature 12: Preservation Tasks ----

    async def get_tasks(self, family_id: uuid.UUID, status: Optional[str] = None) -> list[dict]:
        query = select(PreservationTask).where(PreservationTask.family_id == family_id)
        if status:
            query = query.where(PreservationTask.status == status)
        query = query.order_by(PreservationTask.created_at.desc())
        result = await self.db.execute(query)
        tasks = result.scalars().all()
        response = []
        for t in tasks:
            assignee_name = await self._get_member_name(t.assigned_to)
            response.append({
                "id": t.id, "family_id": t.family_id, "task_type": t.task_type,
                "title": t.title, "description": t.description,
                "assigned_to": t.assigned_to,
                "assigned_to_role": t.assigned_to_role,
                "status": t.status, "priority": t.priority,
                "created_by": t.created_by, "created_at": t.created_at,
                "completed_at": t.completed_at,
                "content_type": t.content_type, "content_id": t.content_id,
                "assignee_name": assignee_name,
            })
        return response

    async def create_task(
        self, family_id: uuid.UUID, payload: PreservationTaskCreate,
        current_user_id: uuid.UUID,
    ) -> dict:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        task = PreservationTask(
            family_id=family_id, task_type=payload.task_type,
            title=payload.title, description=payload.description,
            assigned_to=payload.assigned_to,
            assigned_to_role=payload.assigned_to_role,
            priority=payload.priority,
            content_type=payload.content_type, content_id=payload.content_id,
            created_by=member_id,
        )
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        assignee_name = await self._get_member_name(task.assigned_to)
        return {
            "id": task.id, "family_id": task.family_id, "task_type": task.task_type,
            "title": task.title, "description": task.description,
            "assigned_to": task.assigned_to,
            "assigned_to_role": task.assigned_to_role,
            "status": task.status, "priority": task.priority,
            "created_by": task.created_by, "created_at": task.created_at,
            "completed_at": task.completed_at,
            "content_type": task.content_type, "content_id": task.content_id,
            "assignee_name": assignee_name,
        }

    async def update_task(self, task_id: uuid.UUID, payload: PreservationTaskUpdate) -> Optional[dict]:
        result = await self.db.execute(
            select(PreservationTask).where(PreservationTask.id == task_id)
        )
        task = result.scalars().first()
        if not task:
            return None
        if payload.assigned_to is not None:
            task.assigned_to = payload.assigned_to
        if payload.assigned_to_role is not None:
            task.assigned_to_role = payload.assigned_to_role
        if payload.status is not None:
            task.status = payload.status
            if payload.status == "completed":
                task.completed_at = datetime.now(timezone.utc)
        if payload.priority is not None:
            task.priority = payload.priority
        await self.db.commit()
        await self.db.refresh(task)
        assignee_name = await self._get_member_name(task.assigned_to)
        return {
            "id": task.id, "family_id": task.family_id, "task_type": task.task_type,
            "title": task.title, "description": task.description,
            "assigned_to": task.assigned_to,
            "assigned_to_role": task.assigned_to_role,
            "status": task.status, "priority": task.priority,
            "created_by": task.created_by, "created_at": task.created_at,
            "completed_at": task.completed_at,
            "content_type": task.content_type, "content_id": task.content_id,
            "assignee_name": assignee_name,
        }

    async def generate_tasks(self, family_id: uuid.UUID, current_user_id: uuid.UUID) -> list[dict]:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        existing = await self.db.execute(
            select(PreservationTask).where(
                PreservationTask.family_id == family_id,
                PreservationTask.status == "open",
            )
        )
        existing_tasks = existing.scalars().all()
        existing_types = {t.task_type for t in existing_tasks}

        created = []

        members_result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.family_id == family_id)
        )
        members = members_result.scalars().all()
        members_without_bio = [m for m in members if not m.biography]
        if members_without_bio and "missing_biography" not in existing_types:
            task = PreservationTask(
                family_id=family_id, task_type="missing_biography",
                title=f"Write biographies for {len(members_without_bio)} family members",
                description=f"{len(members_without_bio)} family members are missing their biography.",
                priority="high", created_by=member_id,
            )
            self.db.add(task)
            created.append(task)

        members_without_photo = [m for m in members if not m.photo_url]
        if members_without_photo and "missing_photos" not in existing_types:
            task = PreservationTask(
                family_id=family_id, task_type="missing_photos",
                title=f"Add photos for {len(members_without_photo)} family members",
                description=f"{len(members_without_photo)} family members are missing profile photos.",
                priority="medium", created_by=member_id,
            )
            self.db.add(task)
            created.append(task)

        branch_result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        )
        branches = branch_result.scalars().all()
        branches_without_story = [b for b in branches if not b.branch_story]
        if branches_without_story and "missing_stories" not in existing_types:
            task = PreservationTask(
                family_id=family_id, task_type="missing_stories",
                title=f"Write stories for {len(branches_without_story)} branches",
                description=f"{len(branches_without_story)} branches are missing their branch story.",
                priority="medium", created_by=member_id,
            )
            self.db.add(task)
            created.append(task)

        migration_result = await self.db.execute(
            select(FamilyMigration).where(FamilyMigration.family_id == family_id)
        )
        total_migrations = len(migration_result.scalars().all())
        if total_migrations == 0 and "missing_migration_records" not in existing_types:
            task = PreservationTask(
                family_id=family_id, task_type="missing_migration_records",
                title="Record family migration history",
                description="No migration records found. Document your family's migration journey.",
                priority="medium", created_by=member_id,
            )
            self.db.add(task)
            created.append(task)

        tradition_result = await self.db.execute(
            select(FamilyTradition).where(FamilyTradition.family_id == family_id)
        )
        total_traditions = len(tradition_result.scalars().all())
        if total_traditions == 0 and "missing_traditions" not in existing_types:
            task = PreservationTask(
                family_id=family_id, task_type="missing_traditions",
                title="Document family traditions",
                description="No traditions recorded. Start documenting your family's traditions.",
                priority="medium", created_by=member_id,
            )
            self.db.add(task)
            created.append(task)

        if created:
            await self.db.commit()
            for t in created:
                await self.db.refresh(t)

        all_tasks = await self.get_tasks(family_id)
        return all_tasks

    # ---- Feature 13: Data Quality Monitoring ----

    async def get_data_quality_alerts(
        self, family_id: uuid.UUID, resolved: Optional[bool] = None
    ) -> list[dict]:
        query = select(DataQualityAlert).where(DataQualityAlert.family_id == family_id)
        if resolved is not None:
            query = query.where(DataQualityAlert.resolved == resolved)
        query = query.order_by(DataQualityAlert.created_at.desc())
        result = await self.db.execute(query)
        alerts = result.scalars().all()
        return [{
            "id": a.id, "family_id": a.family_id, "alert_type": a.alert_type,
            "severity": a.severity, "title": a.title, "description": a.description,
            "content_type": a.content_type, "content_id": a.content_id,
            "resolved": a.resolved, "resolved_at": a.resolved_at,
            "created_at": a.created_at,
        } for a in alerts]

    async def check_data_quality(self, family_id: uuid.UUID) -> list[dict]:
        alerts = []
        members_result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.family_id == family_id)
        )
        members = members_result.scalars().all()

        incomplete_profiles = [m for m in members if not m.biography or not m.photo_url]
        if incomplete_profiles:
            for m in incomplete_profiles[:5]:
                alert = DataQualityAlert(
                    family_id=family_id, alert_type="incomplete_profile",
                    severity="medium",
                    title=f"Incomplete profile: {m.first_name} {m.last_name or ''}",
                    description="Missing biography or photo.",
                    content_type="family_member", content_id=m.id,
                )
                self.db.add(alert)
                alerts.append(alert)

        branches_result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        )
        branches = branches_result.scalars().all()
        for b in branches:
            if not b.branch_story:
                alert = DataQualityAlert(
                    family_id=family_id, alert_type="missing_timeline_event",
                    severity="low", title=f"Branch missing story: {b.branch_name}",
                    description="Branch has no story written.",
                    content_type="family_branch", content_id=b.id,
                )
                self.db.add(alert)
                alerts.append(alert)
                break

        if alerts:
            await self.db.commit()
            for a in alerts:
                await self.db.refresh(a)

        return [{
            "id": a.id, "family_id": a.family_id, "alert_type": a.alert_type,
            "severity": a.severity, "title": a.title, "description": a.description,
            "content_type": a.content_type, "content_id": a.content_id,
            "resolved": a.resolved, "resolved_at": a.resolved_at,
            "created_at": a.created_at,
        } for a in alerts]

    async def resolve_alert(self, alert_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(DataQualityAlert).where(DataQualityAlert.id == alert_id)
        )
        alert = result.scalars().first()
        if not alert:
            return False
        alert.resolved = True
        alert.resolved_at = datetime.now(timezone.utc)
        await self.db.commit()
        return True

    # ---- Feature 14: Succession Planning ----

    async def get_succession_plans(self, family_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(SuccessionPlan)
            .where(SuccessionPlan.family_id == family_id)
            .order_by(SuccessionPlan.created_at.desc())
        )
        plans = result.scalars().all()
        response = []
        for p in plans:
            current_holder_name = await self._get_member_name(p.current_holder_id)
            successor_name = await self._get_member_name(p.successor_id)
            branch_name = None
            if p.branch_id:
                br = await self.db.execute(
                    select(FamilyBranch).where(FamilyBranch.id == p.branch_id)
                )
                branch = br.scalars().first()
                branch_name = branch.branch_name if branch else None
            response.append({
                "id": p.id, "family_id": p.family_id,
                "role_type": p.role_type,
                "current_holder_id": p.current_holder_id,
                "successor_id": p.successor_id, "branch_id": p.branch_id,
                "notes": p.notes, "effective_date": p.effective_date,
                "created_at": p.created_at, "updated_at": p.updated_at,
                "current_holder_name": current_holder_name,
                "successor_name": successor_name,
                "branch_name": branch_name,
            })
        return response

    async def create_succession_plan(
        self, family_id: uuid.UUID, payload: SuccessionPlanCreate
    ) -> dict:
        plan = SuccessionPlan(
            family_id=family_id, role_type=payload.role_type,
            current_holder_id=payload.current_holder_id,
            successor_id=payload.successor_id, branch_id=payload.branch_id,
            notes=payload.notes, effective_date=payload.effective_date,
        )
        self.db.add(plan)
        await self.db.commit()
        await self.db.refresh(plan)
        current_holder_name = await self._get_member_name(plan.current_holder_id)
        successor_name = await self._get_member_name(plan.successor_id)
        return {
            "id": plan.id, "family_id": plan.family_id,
            "role_type": plan.role_type,
            "current_holder_id": plan.current_holder_id,
            "successor_id": plan.successor_id, "branch_id": plan.branch_id,
            "notes": plan.notes, "effective_date": plan.effective_date,
            "created_at": plan.created_at, "updated_at": plan.updated_at,
            "current_holder_name": current_holder_name,
            "successor_name": successor_name, "branch_name": None,
        }

    async def update_succession_plan(
        self, plan_id: uuid.UUID, payload: SuccessionPlanUpdate
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(SuccessionPlan).where(SuccessionPlan.id == plan_id)
        )
        plan = result.scalars().first()
        if not plan:
            return None
        if payload.current_holder_id is not None:
            plan.current_holder_id = payload.current_holder_id
        if payload.successor_id is not None:
            plan.successor_id = payload.successor_id
        if payload.notes is not None:
            plan.notes = payload.notes
        if payload.effective_date is not None:
            plan.effective_date = payload.effective_date
        await self.db.commit()
        await self.db.refresh(plan)
        current_holder_name = await self._get_member_name(plan.current_holder_id)
        successor_name = await self._get_member_name(plan.successor_id)
        return {
            "id": plan.id, "family_id": plan.family_id,
            "role_type": plan.role_type,
            "current_holder_id": plan.current_holder_id,
            "successor_id": plan.successor_id, "branch_id": plan.branch_id,
            "notes": plan.notes, "effective_date": plan.effective_date,
            "created_at": plan.created_at, "updated_at": plan.updated_at,
            "current_holder_name": current_holder_name,
            "successor_name": successor_name, "branch_name": None,
        }

    async def delete_succession_plan(self, plan_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(SuccessionPlan).where(SuccessionPlan.id == plan_id)
        )
        plan = result.scalars().first()
        if not plan:
            return False
        await self.db.delete(plan)
        await self.db.commit()
        return True

    # ---- Feature 15: Governance Dashboard ----

    async def get_governance_dashboard(self, family_id: uuid.UUID) -> dict:
        review_items = await self.get_review_queue(family_id)
        review_count = len(review_items)

        vr_result = await self.db.execute(
            select(
                func.count(VerificationRecord.id),
                func.sum(case((VerificationRecord.status == "draft", 1), else_=0)),
                func.sum(case((VerificationRecord.status == "submitted", 1), else_=0)),
                func.sum(case((VerificationRecord.status == "verified", 1), else_=0)),
                func.sum(case((VerificationRecord.status == "historical_claim", 1), else_=0)),
                func.sum(case((VerificationRecord.status == "archived", 1), else_=0)),
            ).where(VerificationRecord.family_id == family_id)
        )
        vr_row = vr_result.fetchone()
        verification_stats = {
            "total_records": vr_row[0] or 0,
            "draft": vr_row[1] or 0,
            "submitted": vr_row[2] or 0,
            "verified": vr_row[3] or 0,
            "historical_claim": vr_row[4] or 0,
            "archived": vr_row[5] or 0,
        }

        preservation_health = await self.get_preservation_health(family_id)

        tasks_result = await self.db.execute(
            select(PreservationTask)
            .where(
                PreservationTask.family_id == family_id,
                PreservationTask.status.in_(["open", "in_progress"]),
            )
            .order_by(PreservationTask.created_at.desc())
        )
        outstanding_tasks_raw = tasks_result.scalars().all()
        outstanding_tasks = []
        for t in outstanding_tasks_raw:
            assignee_name = await self._get_member_name(t.assigned_to)
            outstanding_tasks.append({
                "id": t.id, "family_id": t.family_id, "task_type": t.task_type,
                "title": t.title, "description": t.description,
                "assigned_to": t.assigned_to,
                "assigned_to_role": t.assigned_to_role,
                "status": t.status, "priority": t.priority,
                "created_by": t.created_by, "created_at": t.created_at,
                "completed_at": t.completed_at,
                "content_type": t.content_type, "content_id": t.content_id,
                "assignee_name": assignee_name,
            })

        cust_result = await self.db.execute(
            select(HeritageCustodian).where(
                HeritageCustodian.family_id == family_id,
                HeritageCustodian.is_active == True,
            )
        )
        active_custodians_raw = cust_result.scalars().all()
        active_custodians = []
        for c in active_custodians_raw:
            member_name = await self._get_member_name(c.family_member_id)
            active_custodians.append({
                "id": c.id, "family_id": c.family_id,
                "family_member_id": c.family_member_id,
                "custodian_type": c.custodian_type,
                "branch_id": c.branch_id, "title": c.title,
                "assigned_at": c.assigned_at, "notes": c.notes,
                "is_active": c.is_active,
                "member_name": member_name, "branch_name": None,
            })

        dq_result = await self.db.execute(
            select(DataQualityAlert).where(
                DataQualityAlert.family_id == family_id,
                DataQualityAlert.resolved == False,
            )
        )
        dq_alerts = dq_result.scalars().all()
        data_quality_alerts = [{
            "id": a.id, "family_id": a.family_id, "alert_type": a.alert_type,
            "severity": a.severity, "title": a.title, "description": a.description,
            "content_type": a.content_type, "content_id": a.content_id,
            "resolved": a.resolved, "resolved_at": a.resolved_at,
            "created_at": a.created_at,
        } for a in dq_alerts]

        dup_result = await self.db.execute(
            select(func.count(DuplicateFlag.id)).where(
                DuplicateFlag.family_id == family_id,
                DuplicateFlag.status == "open",
            )
        )
        duplicate_count = dup_result.scalar() or 0

        council_result = await self.db.execute(
            select(func.count(CouncilMember.id)).where(
                CouncilMember.family_id == family_id,
                CouncilMember.is_active == True,
            )
        )
        council_member_count = council_result.scalar() or 0

        sp_result = await self.db.execute(
            select(func.count(SuccessionPlan.id)).where(
                SuccessionPlan.family_id == family_id
            )
        )
        succession_plan_count = sp_result.scalar() or 0

        total_checks = 5
        passed_checks = 0
        if preservation_health["branch_compliance_pct"] >= 50:
            passed_checks += 1
        if preservation_health["verified_records"] >= preservation_health["unverified_records"]:
            passed_checks += 1
        if preservation_health["members_with_bio"] >= preservation_health["total_members"] * 0.5:
            passed_checks += 1
        if preservation_health["documents_with_tags"] >= preservation_health["total_documents"] * 0.3:
            passed_checks += 1
        if preservation_health["total_stories"] > 0:
            passed_checks += 1
        governance_score = round((passed_checks / total_checks) * 100, 1)

        return {
            "pending_reviews": review_items,
            "pending_review_count": review_count,
            "verification_stats": verification_stats,
            "preservation_health": preservation_health,
            "outstanding_tasks": outstanding_tasks,
            "outstanding_task_count": len(outstanding_tasks),
            "custodian_count": len(active_custodians),
            "active_custodians": active_custodians,
            "data_quality_alerts": data_quality_alerts,
            "data_quality_alert_count": len(dq_alerts),
            "duplicate_count": duplicate_count,
            "council_member_count": council_member_count,
            "succession_plan_count": succession_plan_count,
            "branch_compliance": None,
            "governance_score": governance_score,
        }

    # ---- Feature 16: Viewer-Centric Governance ----

    async def get_viewer_governance(
        self, family_id: uuid.UUID, current_user_id: uuid.UUID
    ) -> dict:
        member_id = await self._get_family_member_id(family_id, current_user_id)
        if not member_id:
            return {
                "your_roles": [], "your_custodianships": [],
                "your_council_memberships": [], "your_tasks": [],
                "your_pending_reviews": [], "your_contributions": 0,
                "your_branch_responsibilities": [],
            }

        roles_result = await self.db.execute(
            select(FamilyMemberRole).where(
                FamilyMemberRole.family_id == family_id,
                FamilyMemberRole.family_member_id == member_id,
            )
        )
        roles = roles_result.scalars().all()
        your_roles = []
        for r in roles:
            your_roles.append({
                "id": r.id, "family_id": r.family_id,
                "family_member_id": r.family_member_id, "role": r.role,
                "branch_id": r.branch_id, "assigned_by": r.assigned_by,
                "assigned_at": r.assigned_at, "expires_at": r.expires_at,
                "member_name": None, "branch_name": None,
            })

        cust_result = await self.db.execute(
            select(HeritageCustodian).where(
                HeritageCustodian.family_id == family_id,
                HeritageCustodian.family_member_id == member_id,
                HeritageCustodian.is_active == True,
            )
        )
        custodians = cust_result.scalars().all()
        your_custodianships = []
        for c in custodians:
            your_custodianships.append({
                "id": c.id, "family_id": c.family_id,
                "family_member_id": c.family_member_id,
                "custodian_type": c.custodian_type,
                "branch_id": c.branch_id, "title": c.title,
                "assigned_at": c.assigned_at, "notes": c.notes,
                "is_active": c.is_active,
                "member_name": None, "branch_name": None,
            })

        council_result = await self.db.execute(
            select(CouncilMember).where(
                CouncilMember.family_id == family_id,
                CouncilMember.family_member_id == member_id,
                CouncilMember.is_active == True,
            )
        )
        council_mems = council_result.scalars().all()
        your_council_memberships = []
        for cm in council_mems:
            your_council_memberships.append({
                "id": cm.id, "family_id": cm.family_id,
                "family_member_id": cm.family_member_id,
                "council_role": cm.council_role, "title": cm.title,
                "appointed_at": cm.appointed_at, "expires_at": cm.expires_at,
                "is_active": cm.is_active,
                "member_name": None,
            })

        tasks_result = await self.db.execute(
            select(PreservationTask).where(
                PreservationTask.family_id == family_id,
                PreservationTask.assigned_to == member_id,
                PreservationTask.status.in_(["open", "in_progress"]),
            )
        )
        tasks_raw = tasks_result.scalars().all()
        your_tasks = []
        for t in tasks_raw:
            your_tasks.append({
                "id": t.id, "family_id": t.family_id, "task_type": t.task_type,
                "title": t.title, "description": t.description,
                "assigned_to": t.assigned_to,
                "assigned_to_role": t.assigned_to_role,
                "status": t.status, "priority": t.priority,
                "created_by": t.created_by, "created_at": t.created_at,
                "completed_at": t.completed_at,
                "content_type": t.content_type, "content_id": t.content_id,
                "assignee_name": None,
            })

        review_result = await self.db.execute(
            select(VerificationRecord).where(
                VerificationRecord.family_id == family_id,
                VerificationRecord.status == "submitted",
                VerificationRecord.submitted_by == member_id,
            )
        )
        review_items = review_result.scalars().all()
        your_pending_reviews = []
        for item in review_items:
            submitter_name = await self._get_member_name(item.submitted_by)
            content_title = await self._get_content_title(item.content_type, item.content_id)
            your_pending_reviews.append({
                "id": item.id,
                "content_type": item.content_type,
                "content_id": item.content_id,
                "status": item.status,
                "submitted_by": item.submitted_by,
                "submitter_name": submitter_name,
                "submitted_at": item.submitted_at,
                "content_title": content_title,
            })

        story_result = await self.db.execute(
            select(func.count(FamilyStory.id)).where(
                FamilyStory.family_id == family_id,
                FamilyStory.author_member_id == member_id,
            )
        )
        your_contributions = story_result.scalar() or 0

        branch_member_result = await self.db.execute(
            select(FamilyBranch).join(
                BranchMember, BranchMember.branch_id == FamilyBranch.id
            ).where(
                FamilyBranch.family_id == family_id,
                BranchMember.member_id == member_id,
            )
        )
        branch_responsibilities = []
        for b in branch_member_result.scalars().all():
            branch_responsibilities.append({
                "branch_id": b.id,
                "branch_name": b.branch_name,
                "branch_role": "member",
            })

        return {
            "your_roles": your_roles,
            "your_custodianships": your_custodianships,
            "your_council_memberships": your_council_memberships,
            "your_tasks": your_tasks,
            "your_pending_reviews": your_pending_reviews,
            "your_contributions": your_contributions,
            "your_branch_responsibilities": branch_responsibilities,
        }



