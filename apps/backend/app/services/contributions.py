import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.contributions import (
    Contribution,
    ContributionVersion,
    Review,
    Verification,
    ModerationAction,
    PublicationEvent
)
from app.models.registry import HeritageAsset, IntangibleHeritage
from app.repositories.contributions import (
    ContributionRepository,
    ReviewRepository,
    VerificationRepository,
    ModerationRepository
)
from app.repositories.registry import HeritageRepository
from app.services.workflow import WorkflowEngine
from app.core.exceptions import (
    ValidationException,
    NotFoundException,
    ForbiddenException
)


class CreateContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.asset_repo = HeritageRepository(db)

    async def create_draft(self, payload: Any, contributor_id: uuid.UUID, actor_email: str) -> Contribution:
        # Validate asset if editing
        if payload.heritage_asset_id:
            asset = await self.asset_repo.get_by_id(payload.heritage_asset_id)
            if not asset:
                raise ValidationException("Target heritage asset does not exist")

        contrib = Contribution(
            id=uuid.uuid4(),
            heritage_asset_id=payload.heritage_asset_id,
            contributor_id=contributor_id,
            title=payload.title,
            description=payload.description,
            change_summary=payload.change_summary,
            payload=payload.payload,
            status="draft"
        )
        
        created_contrib = await self.contrib_repo.create(contrib)
        
        # Save version 1
        version = ContributionVersion(
            id=uuid.uuid4(),
            contribution_id=created_contrib.id,
            version_number=1,
            snapshot_payload=payload.payload,
            editor_id=contributor_id
        )
        await self.contrib_repo.create_version(version)

        # Audit log
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="contribution_created",
            metadata_json={"contribution_id": str(created_contrib.id)}
        )
        self.db.add(audit_evt)

        await self.db.commit()
        return created_contrib

class UpdateContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)

    async def update_draft(self, contrib_id: uuid.UUID, payload: Any, editor_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        if contrib.contributor_id != editor_id:
            raise ForbiddenException("You are not authorized to edit this contribution draft")

        # Can only update in draft or changes_requested
        if contrib.status not in {"draft", "changes_requested"}:
            raise ValidationException(f"Cannot edit contribution in status: '{contrib.status}'")

        if payload.title is not None:
            contrib.title = payload.title
        if payload.description is not None:
            contrib.description = payload.description
        if payload.change_summary is not None:
            contrib.change_summary = payload.change_summary
        if payload.payload is not None:
            contrib.payload = payload.payload

        # Increment version
        latest_ver = await self.contrib_repo.get_latest_version_number(contrib_id)
        version = ContributionVersion(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            version_number=latest_ver + 1,
            snapshot_payload=contrib.payload,
            editor_id=editor_id
        )
        await self.contrib_repo.create_version(version)

        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        # Audit log
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="contribution_updated",
            metadata_json={"contribution_id": str(contrib.id), "version": latest_ver + 1}
        )
        self.db.add(audit_evt)

        await self.db.commit()
        return contrib

class SubmitContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.mod_repo = ModerationRepository(db)

    async def submit(self, contrib_id: uuid.UUID, actor_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        WorkflowEngine.validate_transition(contrib.status, "submitted")
        contrib.status = "submitted"
        contrib.submitted_at = datetime.now(timezone.utc)
        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        # Log moderation action
        action = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=actor_id,
            action_type="submitted",
            reason="Submitted for verification and review"
        )
        await self.mod_repo.create_action(action)

        # Audit log
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="contribution_submitted",
            metadata_json={"contribution_id": str(contrib.id)}
        )
        self.db.add(audit_evt)

        await self.db.commit()
        return contrib

class ReviewContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.review_repo = ReviewRepository(db)
        self.mod_repo = ModerationRepository(db)

    async def review(self, contrib_id: uuid.UUID, decision: str, comments: str, confidence_score: float, reviewer_id: uuid.UUID, actor_email: str) -> Review:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        # Validate that the contribution is reviewable
        if contrib.status not in {"submitted", "under_review"}:
            raise ValidationException(f"Cannot submit reviews on contribution in status: '{contrib.status}'")

        # Auto transition to under_review if submitted
        if contrib.status == "submitted":
            WorkflowEngine.validate_transition(contrib.status, "under_review")
            contrib.status = "under_review"
            self.db.add(contrib)
            
            action = ModerationAction(
                id=uuid.uuid4(),
                contribution_id=contrib.id,
                actor_id=reviewer_id,
                action_type="under_review",
                reason="Review commenced by researcher"
            )
            await self.mod_repo.create_action(action)

        # Create Review
        rev = Review(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            reviewer_id=reviewer_id,
            decision=decision,
            comments=comments,
            confidence_score=confidence_score
        )
        await self.review_repo.create(rev)

        # Log review mod action
        action_rev = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=reviewer_id,
            action_type=f"reviewed_{decision}",
            reason=comments
        )
        await self.mod_repo.create_action(action_rev)

        # Audit
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="review_completed",
            metadata_json={"contribution_id": str(contrib.id), "decision": decision}
        )
        self.db.add(audit_evt)

        await self.db.commit()
        return rev

class ApproveContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.mod_repo = ModerationRepository(db)
        self.review_repo = ReviewRepository(db)

    async def approve(self, contrib_id: uuid.UUID, reason: str, actor_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        # No approval without review
        reviewss = await self.review_repo.list_by_contribution(contrib_id)
        if not reviewss:
            raise ValidationException("Cannot approve a contribution without at least one review")

        WorkflowEngine.validate_transition(contrib.status, "approved")
        contrib.status = "approved"
        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        action = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=actor_id,
            action_type="approved",
            reason=reason
        )
        await self.mod_repo.create_action(action)

        await self.db.commit()
        return contrib

class RejectContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.mod_repo = ModerationRepository(db)

    async def reject(self, contrib_id: uuid.UUID, reason: str, actor_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        WorkflowEngine.validate_transition(contrib.status, "rejected")
        contrib.status = "rejected"
        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        action = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=actor_id,
            action_type="rejected",
            reason=reason
        )
        await self.mod_repo.create_action(action)

        await self.db.commit()
        return contrib

class RequestChangesService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.mod_repo = ModerationRepository(db)

    async def request_changes(self, contrib_id: uuid.UUID, reason: str, actor_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        WorkflowEngine.validate_transition(contrib.status, "changes_requested")
        contrib.status = "changes_requested"
        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        action = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=actor_id,
            action_type="changes_requested",
            reason=reason
        )
        await self.mod_repo.create_action(action)

        await self.db.commit()
        return contrib

class PublishContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.asset_repo = HeritageRepository(db)
        self.ver_repo = VerificationRepository(db)
        self.mod_repo = ModerationRepository(db)

    async def publish(self, contrib_id: uuid.UUID, publisher_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        # Validate approved state
        if contrib.status != "approved":
            raise ValidationException("Cannot publish a contribution that is not approved")

        # Validate verification
        verifications = await self.ver_repo.list_by_contribution(contrib_id)
        has_active_verification = any(v.verification_status == "verified" for v in verifications)
        if not has_active_verification:
            raise ValidationException("Cannot publish a contribution without at least one 'verified' verification verification check")

        # Apply changes to target HeritageAsset
        target_asset = None
        if contrib.heritage_asset_id is None:
            # Create new HeritageAsset from payload
            payload_data = contrib.payload
            target_asset = HeritageAsset(
                id=uuid.uuid4(),
                asset_code=payload_data.get("asset_code"),
                title=payload_data.get("title"),
                slug=payload_data.get("slug"),
                summary=payload_data.get("summary"),
                description=payload_data.get("description"),
                heritage_type=payload_data.get("heritage_type", "tangible"),
                preservation_status=payload_data.get("preservation_status", "intact"),
                visibility_level=payload_data.get("visibility_level", "public"),
                verification_status="verified",
                category_id=uuid.UUID(payload_data["category_id"]) if payload_data.get("category_id") else None,
                historical_period_id=uuid.UUID(payload_data["historical_period_id"]) if payload_data.get("historical_period_id") else None,
                location_id=uuid.UUID(payload_data["location_id"]) if payload_data.get("location_id") else None,
                created_by=actor_email,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )
            
            # Map Intangible if type matches
            if target_asset.heritage_type == "intangible" and payload_data.get("intangible_details"):
                det = payload_data["intangible_details"]
                target_asset.intangible_details = IntangibleHeritage(
                    heritage_asset_id=target_asset.id,
                    practice_frequency=det.get("practice_frequency"),
                    associated_community=det.get("associated_community"),
                    threat_level=det.get("threat_level", "low"),
                    documentation_status=det.get("documentation_status", "undocumented")
                )
            
            self.db.add(target_asset)
            await self.db.flush()
            contrib.heritage_asset_id = target_asset.id
        else:
            # Update existing HeritageAsset
            target_asset = await self.asset_repo.get_by_id(contrib.heritage_asset_id)
            if not target_asset:
                raise NotFoundException("Target heritage asset not found")

            payload_data = contrib.payload
            if "title" in payload_data and payload_data["title"] is not None:
                target_asset.title = payload_data["title"]
            if "slug" in payload_data and payload_data["slug"] is not None:
                target_asset.slug = payload_data["slug"]
            if "summary" in payload_data and payload_data["summary"] is not None:
                target_asset.summary = payload_data["summary"]
            if "description" in payload_data and payload_data["description"] is not None:
                target_asset.description = payload_data["description"]
            if "preservation_status" in payload_data and payload_data["preservation_status"] is not None:
                target_asset.preservation_status = payload_data["preservation_status"]
            if "visibility_level" in payload_data and payload_data["visibility_level"] is not None:
                target_asset.visibility_level = payload_data["visibility_level"]
            
            target_asset.updated_by = actor_email
            target_asset.updated_at = datetime.now(timezone.utc)
            self.db.add(target_asset)

        # Finalize contribution status
        WorkflowEngine.validate_transition(contrib.status, "published")
        contrib.status = "published"
        contrib.published_at = datetime.now(timezone.utc)
        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        # Log moderation action
        action = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=publisher_id,
            action_type="published",
            reason="Approved changes applied to production registry"
        )
        await self.mod_repo.create_action(action)

        # Create PublicationEvent
        pub_evt = PublicationEvent(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            heritage_asset_id=target_asset.id,
            publisher_id=publisher_id,
            published_at=datetime.now(timezone.utc),
            details={"changes": contrib.payload}
        )
        self.db.add(pub_evt)

        # Audit
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="contribution_published",
            metadata_json={"contribution_id": str(contrib.id), "asset_id": str(target_asset.id)}
        )
        self.db.add(audit_evt)

        await self.db.commit()
        return contrib

class ArchiveContributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.mod_repo = ModerationRepository(db)

    async def archive(self, contrib_id: uuid.UUID, actor_id: uuid.UUID, actor_email: str) -> Contribution:
        contrib = await self.contrib_repo.get_by_id(contrib_id)
        if not contrib:
            raise NotFoundException("Contribution not found")

        WorkflowEngine.validate_transition(contrib.status, "archived")
        contrib.status = "archived"
        contrib.updated_at = datetime.now(timezone.utc)
        self.db.add(contrib)

        action = ModerationAction(
            id=uuid.uuid4(),
            contribution_id=contrib.id,
            actor_id=actor_id,
            action_type="archived",
            reason="Contribution archived from queue"
        )
        await self.mod_repo.create_action(action)

        # Audit
        from app.models.auth import AuditEvent
        audit_evt = AuditEvent(
            id=uuid.uuid4(),
            actor=actor_email,
            event="contribution_archived",
            metadata_json={"contribution_id": str(contrib.id)}
        )
        self.db.add(audit_evt)

        await self.db.commit()
        return contrib
