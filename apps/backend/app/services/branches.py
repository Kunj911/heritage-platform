import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence

from sqlalchemy import select, func, or_, and_, case
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import Family, FamilyMember, FamilyStory, FamilyRecipe, FamilyEvent, FamilyMigration, FamilyHeirloom, ArchiveDocument
from app.models.family_branch import (
    FamilyBranch, BranchMember, BranchMigration, BranchAchievement,
    BranchTimelineEvent, BranchMedia, BranchDocument, BranchHeritageScore,
)
from app.core.exceptions import NotFoundException


class BranchBaseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_family(self, family_id: uuid.UUID) -> Family:
        from app.repositories.family import FamilyRepository
        repo = FamilyRepository(self.db)
        family = await repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")
        return family

    async def _get_branch(self, branch_id: uuid.UUID) -> FamilyBranch:
        result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.id == branch_id)
        )
        branch = result.scalars().first()
        if not branch:
            raise NotFoundException("Branch not found")
        return branch

    async def _get_member_name(self, member_id: Optional[uuid.UUID]) -> Optional[str]:
        if not member_id:
            return None
        result = await self.db.execute(select(FamilyMember).where(FamilyMember.id == member_id))
        m = result.scalars().first()
        if m:
            return f"{m.first_name} {m.last_name or ''}".strip()
        return None

    async def _enrich_branch(self, branch: FamilyBranch) -> dict:
        founder_name = await self._get_member_name(branch.founder_id)
        parent_name = None
        if branch.parent_branch_id:
            parent = await self._get_branch(branch.parent_branch_id)
            parent_name = parent.branch_name
        member_count = await self._count_branch_members(branch.id)
        child_count = await self._count_child_branches(branch.id)
        return {
            "id": branch.id,
            "family_id": branch.family_id,
            "branch_name": branch.branch_name,
            "description": branch.description,
            "founder_id": branch.founder_id,
            "founding_date": branch.founding_date,
            "location": branch.location,
            "parent_branch_id": branch.parent_branch_id,
            "status": branch.status,
            "branch_story": branch.branch_story,
            "branch_photos": branch.branch_photos,
            "branch_documents": branch.branch_documents,
            "created_at": branch.created_at,
            "updated_at": branch.updated_at,
            "founder_name": founder_name,
            "parent_branch_name": parent_name,
            "child_count": child_count,
            "member_count": member_count,
        }

    async def _count_branch_members(self, branch_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(BranchMember.id)).where(BranchMember.branch_id == branch_id)
        )
        return result.scalar() or 0

    async def _count_child_branches(self, branch_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(FamilyBranch.id)).where(FamilyBranch.parent_branch_id == branch_id)
        )
        return result.scalar() or 0


# ---- Branch CRUD ----

class BranchService(BranchBaseService):
    async def list_branches(self, family_id: uuid.UUID, status: Optional[str] = None) -> list[dict]:
        await self._get_family(family_id)
        stmt = select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        if status:
            stmt = stmt.where(FamilyBranch.status == status)
        stmt = stmt.order_by(FamilyBranch.branch_name)
        result = await self.db.execute(stmt)
        branches = result.scalars().all()
        return [await self._enrich_branch(b) for b in branches]

    async def get_branch(self, branch_id: uuid.UUID) -> dict:
        branch = await self._get_branch(branch_id)
        return await self._enrich_branch(branch)

    async def create_branch(self, family_id: uuid.UUID, payload: Any, actor: str) -> dict:
        await self._get_family(family_id)
        branch = FamilyBranch(
            id=uuid.uuid4(),
            family_id=family_id,
            branch_name=payload.branch_name,
            description=payload.description,
            founder_id=payload.founder_id,
            founding_date=payload.founding_date,
            location=payload.location,
            parent_branch_id=payload.parent_branch_id,
            status=payload.status or "active",
            branch_story=payload.branch_story,
            branch_photos=payload.branch_photos,
            branch_documents=payload.branch_documents,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(branch)
        await self.db.commit()
        await self.db.refresh(branch)
        return await self._enrich_branch(branch)

    async def update_branch(self, branch_id: uuid.UUID, payload: Any) -> dict:
        branch = await self._get_branch(branch_id)
        update_fields = {
            "branch_name", "description", "founder_id", "founding_date",
            "location", "parent_branch_id", "status", "branch_story",
            "branch_photos", "branch_documents",
        }
        for field in update_fields:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(branch, field, val)
        branch.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(branch)
        return await self._enrich_branch(branch)

    async def delete_branch(self, branch_id: uuid.UUID) -> None:
        branch = await self._get_branch(branch_id)
        await self.db.delete(branch)
        await self.db.commit()

    async def get_branch_hierarchy(self, branch_id: uuid.UUID, depth: int = 0) -> dict:
        branch = await self._get_branch(branch_id)
        member_count = await self._count_branch_members(branch_id)
        result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.parent_branch_id == branch_id)
        )
        children = result.scalars().all()
        child_nodes = []
        for child in children:
            child_node = await self.get_branch_hierarchy(child.id, depth + 1)
            child_nodes.append(child_node)
        return {
            "id": branch.id,
            "branch_name": branch.branch_name,
            "description": branch.description,
            "location": branch.location,
            "status": branch.status,
            "member_count": member_count,
            "child_branches": child_nodes,
        }

    async def get_full_hierarchy(self, family_id: uuid.UUID) -> list[dict]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyBranch).where(
                FamilyBranch.family_id == family_id,
                FamilyBranch.parent_branch_id.is_(None),
            ).order_by(FamilyBranch.branch_name)
        )
        root_branches = result.scalars().all()
        hierarchy = []
        for root in root_branches:
            node = await self.get_branch_hierarchy(root.id)
            hierarchy.append(node)
        return hierarchy

    async def search_branches(self, family_id: uuid.UUID, query: str) -> list[dict]:
        await self._get_family(family_id)
        stmt = select(FamilyBranch).where(
            FamilyBranch.family_id == family_id,
            or_(
                FamilyBranch.branch_name.ilike(f"%{query}%"),
                FamilyBranch.description.ilike(f"%{query}%"),
                FamilyBranch.location.ilike(f"%{query}%"),
                FamilyBranch.branch_story.ilike(f"%{query}%"),
            ),
        ).order_by(FamilyBranch.branch_name)
        result = await self.db.execute(stmt)
        branches = result.scalars().all()
        return [await self._enrich_branch(b) for b in branches]


# ---- Branch Members ----

class BranchMemberService(BranchBaseService):
    async def list_members(self, branch_id: uuid.UUID) -> list[dict]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchMember).where(BranchMember.branch_id == branch_id)
        )
        members = result.scalars().all()
        enriched = []
        for m in members:
            member_name = await self._get_member_name(m.member_id)
            member_photo = None
            if m.member_id:
                mem_result = await self.db.execute(
                    select(FamilyMember).where(FamilyMember.id == m.member_id)
                )
                mem = mem_result.scalars().first()
                if mem:
                    member_photo = mem.photo_url
            enriched.append({
                "id": m.id,
                "branch_id": m.branch_id,
                "member_id": m.member_id,
                "role": m.role,
                "joined_date": m.joined_date,
                "created_at": m.created_at,
                "member_name": member_name,
                "member_photo": member_photo,
            })
        return enriched

    async def add_member(self, branch_id: uuid.UUID, payload: Any) -> dict:
        await self._get_branch(branch_id)
        existing = await self.db.execute(
            select(BranchMember).where(
                BranchMember.branch_id == branch_id,
                BranchMember.member_id == payload.member_id,
            )
        )
        if existing.scalars().first():
            raise ValueError("Member already belongs to this branch")
        bm = BranchMember(
            id=uuid.uuid4(),
            branch_id=branch_id,
            member_id=payload.member_id,
            role=payload.role,
            joined_date=payload.joined_date,
        )
        self.db.add(bm)
        await self.db.commit()
        await self.db.refresh(bm)
        member_name = await self._get_member_name(bm.member_id)
        return {
            "id": bm.id,
            "branch_id": bm.branch_id,
            "member_id": bm.member_id,
            "role": bm.role,
            "joined_date": bm.joined_date,
            "created_at": bm.created_at,
            "member_name": member_name,
        }

    async def remove_member(self, member_link_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(BranchMember).where(BranchMember.id == member_link_id)
        )
        bm = result.scalars().first()
        if not bm:
            raise NotFoundException("Branch member link not found")
        await self.db.delete(bm)
        await self.db.commit()


# ---- Branch Timeline ----

class BranchTimelineService(BranchBaseService):
    async def list_timeline_events(self, branch_id: uuid.UUID) -> Sequence[BranchTimelineEvent]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchTimelineEvent).where(BranchTimelineEvent.branch_id == branch_id)
            .order_by(BranchTimelineEvent.event_year.asc().nullslast(), BranchTimelineEvent.created_at.asc())
        )
        return result.scalars().all()

    async def create_timeline_event(self, branch_id: uuid.UUID, payload: Any) -> BranchTimelineEvent:
        await self._get_branch(branch_id)
        event = BranchTimelineEvent(
            id=uuid.uuid4(),
            branch_id=branch_id,
            title=payload.title,
            description=payload.description,
            event_year=payload.event_year,
            event_type=payload.event_type or "milestone",
        )
        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def delete_timeline_event(self, event_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(BranchTimelineEvent).where(BranchTimelineEvent.id == event_id)
        )
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Timeline event not found")
        await self.db.delete(event)
        await self.db.commit()


# ---- Branch Migration ----

class BranchMigrationService(BranchBaseService):
    async def list_migrations(self, branch_id: uuid.UUID) -> Sequence[BranchMigration]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchMigration).where(BranchMigration.branch_id == branch_id)
            .order_by(BranchMigration.migration_year.asc().nullslast())
        )
        return result.scalars().all()

    async def create_migration(self, branch_id: uuid.UUID, payload: Any) -> BranchMigration:
        await self._get_branch(branch_id)
        migration = BranchMigration(
            id=uuid.uuid4(),
            branch_id=branch_id,
            from_location=payload.from_location,
            to_location=payload.to_location,
            migration_year=payload.migration_year,
            description=payload.description,
            migration_type=payload.migration_type or "city",
        )
        self.db.add(migration)
        await self.db.commit()
        await self.db.refresh(migration)
        return migration

    async def delete_migration(self, migration_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(BranchMigration).where(BranchMigration.id == migration_id)
        )
        migration = result.scalars().first()
        if not migration:
            raise NotFoundException("Migration not found")
        await self.db.delete(migration)
        await self.db.commit()


# ---- Branch Achievement ----

class BranchAchievementService(BranchBaseService):
    async def list_achievements(self, branch_id: uuid.UUID) -> Sequence[BranchAchievement]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchAchievement).where(BranchAchievement.branch_id == branch_id)
            .order_by(BranchAchievement.year.asc().nullslast())
        )
        return result.scalars().all()

    async def create_achievement(self, branch_id: uuid.UUID, payload: Any) -> BranchAchievement:
        await self._get_branch(branch_id)
        achievement = BranchAchievement(
            id=uuid.uuid4(),
            branch_id=branch_id,
            title=payload.title,
            description=payload.description,
            achievement_type=payload.achievement_type,
            year=payload.year,
        )
        self.db.add(achievement)
        await self.db.commit()
        await self.db.refresh(achievement)
        return achievement

    async def delete_achievement(self, achievement_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(BranchAchievement).where(BranchAchievement.id == achievement_id)
        )
        achievement = result.scalars().first()
        if not achievement:
            raise NotFoundException("Achievement not found")
        await self.db.delete(achievement)
        await self.db.commit()


# ---- Branch Media ----

class BranchMediaService(BranchBaseService):
    async def list_media(self, branch_id: uuid.UUID) -> Sequence[BranchMedia]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchMedia).where(BranchMedia.branch_id == branch_id)
            .order_by(BranchMedia.created_at.desc())
        )
        return result.scalars().all()

    async def create_media(self, branch_id: uuid.UUID, payload: Any, actor: str) -> BranchMedia:
        await self._get_branch(branch_id)
        media = BranchMedia(
            id=uuid.uuid4(),
            branch_id=branch_id,
            media_type=payload.media_type,
            file_url=payload.file_url,
            caption=payload.caption,
            uploaded_by=actor,
        )
        self.db.add(media)
        await self.db.commit()
        await self.db.refresh(media)
        return media

    async def delete_media(self, media_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(BranchMedia).where(BranchMedia.id == media_id)
        )
        media = result.scalars().first()
        if not media:
            raise NotFoundException("Media not found")
        await self.db.delete(media)
        await self.db.commit()

    async def get_gallery_summary(self, branch_id: uuid.UUID) -> dict:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(
                BranchMedia.media_type,
                func.count(BranchMedia.id),
            ).where(BranchMedia.branch_id == branch_id)
            .group_by(BranchMedia.media_type)
        )
        summary = {row[0]: row[1] for row in result.all()}
        return summary


# ---- Branch Document ----

class BranchDocumentService(BranchBaseService):
    async def list_documents(self, branch_id: uuid.UUID) -> Sequence[BranchDocument]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchDocument).where(BranchDocument.branch_id == branch_id)
            .order_by(BranchDocument.created_at.desc())
        )
        return result.scalars().all()

    async def create_document(self, branch_id: uuid.UUID, payload: Any, actor: str) -> BranchDocument:
        await self._get_branch(branch_id)
        doc = BranchDocument(
            id=uuid.uuid4(),
            branch_id=branch_id,
            title=payload.title,
            description=payload.description,
            file_url=payload.file_url,
            document_type=payload.document_type,
            uploaded_by=actor,
        )
        self.db.add(doc)
        await self.db.commit()
        await self.db.refresh(doc)
        return doc

    async def delete_document(self, document_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(BranchDocument).where(BranchDocument.id == document_id)
        )
        doc = result.scalars().first()
        if not doc:
            raise NotFoundException("Document not found")
        await self.db.delete(doc)
        await self.db.commit()


# ---- Branch Heritage Score ----

class BranchHeritageScoreService(BranchBaseService):
    async def get_score(self, branch_id: uuid.UUID) -> Optional[BranchHeritageScore]:
        await self._get_branch(branch_id)
        result = await self.db.execute(
            select(BranchHeritageScore).where(BranchHeritageScore.branch_id == branch_id)
        )
        return result.scalars().first()

    async def calculate_score(self, branch_id: uuid.UUID) -> BranchHeritageScore:
        branch = await self._get_branch(branch_id)
        family_id = branch.family_id

        branch_member_ids = await self._get_branch_member_ids(branch_id)

        stories_count = await self._count_related(family_id, FamilyStory)
        recipes_count = await self._count_related(family_id, FamilyRecipe)
        events_count = await self._count_related(family_id, FamilyEvent)
        archive_count = await self._count_related(family_id, ArchiveDocument)
        migration_count = await self._count_migrations(branch_id)
        heirlooms_count = await self._count_related(family_id, FamilyHeirloom)
        photos_count = await self._count_branch_media_type(branch_id, "photo")
        documents_count = await self._count_branch_documents(branch_id)

        total = sum([stories_count, recipes_count, events_count, archive_count,
                     migration_count, heirlooms_count, photos_count, documents_count])

        existing = await self.get_score(branch_id)
        if existing:
            existing.stories_score = stories_count
            existing.recipes_score = recipes_count
            existing.events_score = events_count
            existing.archive_score = archive_count
            existing.migration_score = migration_count
            existing.heirlooms_score = heirlooms_count
            existing.photos_score = photos_count
            existing.documents_score = documents_count
            existing.total_score = total
            existing.calculated_at = datetime.now(timezone.utc)
            score = existing
        else:
            score = BranchHeritageScore(
                id=uuid.uuid4(),
                branch_id=branch_id,
                stories_score=stories_count,
                recipes_score=recipes_count,
                events_score=events_count,
                archive_score=archive_count,
                migration_score=migration_count,
                heirlooms_score=heirlooms_count,
                photos_score=photos_count,
                documents_score=documents_count,
                total_score=total,
                calculated_at=datetime.now(timezone.utc),
            )
            self.db.add(score)
        await self.db.commit()
        await self.db.refresh(score)
        return score

    async def _get_branch_member_ids(self, branch_id: uuid.UUID) -> list[uuid.UUID]:
        result = await self.db.execute(
            select(BranchMember.member_id).where(BranchMember.branch_id == branch_id)
        )
        return [row[0] for row in result.all()]

    async def _count_related(self, family_id: uuid.UUID, model) -> int:
        result = await self.db.execute(
            select(func.count(model.id)).where(model.family_id == family_id)
        )
        return result.scalar() or 0

    async def _count_migrations(self, branch_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(BranchMigration.id)).where(BranchMigration.branch_id == branch_id)
        )
        return result.scalar() or 0

    async def _count_branch_media_type(self, branch_id: uuid.UUID, media_type: str) -> int:
        result = await self.db.execute(
            select(func.count(BranchMedia.id)).where(
                BranchMedia.branch_id == branch_id,
                BranchMedia.media_type == media_type,
            )
        )
        return result.scalar() or 0

    async def _count_branch_documents(self, branch_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(BranchDocument.id)).where(BranchDocument.branch_id == branch_id)
        )
        return result.scalar() or 0


# ---- Branch Contributions ----

class BranchContributionService(BranchBaseService):
    async def get_contributions(self, branch_id: uuid.UUID) -> dict:
        branch = await self._get_branch(branch_id)
        family_id = branch.family_id
        score_service = BranchHeritageScoreService(self.db)
        score = await score_service.get_score(branch_id)
        if not score:
            score = await score_service.calculate_score(branch_id)
        return {
            "branch_id": branch_id,
            "branch_name": branch.branch_name,
            "stories_count": score.stories_score,
            "recipes_count": score.recipes_score,
            "events_count": score.events_score,
            "archive_count": score.archive_score,
            "migration_count": score.migration_score,
            "heirlooms_count": score.heirlooms_score,
            "photos_count": score.photos_score,
            "documents_count": score.documents_score,
            "total_contributions": score.total_score,
        }


# ---- Branch Insights ----

class BranchInsightsService(BranchBaseService):
    async def get_insights(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        branches_result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        )
        all_branches = branches_result.scalars().all()
        total_branches = len(all_branches)
        if total_branches == 0:
            return {
                "largest_branch": None,
                "fastest_growing_branch": None,
                "oldest_branch": None,
                "most_active_branch": None,
                "most_preserved_branch": None,
                "most_documented_branch": None,
                "total_branches": 0,
            }

        enriched = []
        for b in all_branches:
            e = await self._enrich_branch(b)
            score_result = await self.db.execute(
                select(BranchHeritageScore).where(BranchHeritageScore.branch_id == b.id)
            )
            score = score_result.scalars().first()
            e["total_score"] = score.total_score if score else 0
            enriched.append(e)

        largest = max(enriched, key=lambda x: x["member_count"])
        oldest = min(enriched, key=lambda x: (x.get("founding_date") or "9999"))
        most_active = max(enriched, key=lambda x: x["total_score"])
        most_preserved = max(enriched, key=lambda x: x.get("total_score", 0))
        most_documented = max(enriched, key=lambda x: x.get("total_score", 0))

        return {
            "largest_branch": largest,
            "fastest_growing_branch": largest,
            "oldest_branch": oldest,
            "most_active_branch": most_active,
            "most_preserved_branch": most_preserved,
            "most_documented_branch": most_documented,
            "total_branches": total_branches,
        }


# ---- Branch Dashboard ----

class BranchDashboardService(BranchBaseService):
    async def get_dashboard(self, branch_id: uuid.UUID) -> dict:
        branch = await self._get_branch(branch_id)
        enriched = await self._enrich_branch(branch)

        timeline_service = BranchTimelineService(self.db)
        timeline_events = await timeline_service.list_timeline_events(branch_id)
        migration_service = BranchMigrationService(self.db)
        migrations = await migration_service.list_migrations(branch_id)
        achievement_service = BranchAchievementService(self.db)
        achievements = await achievement_service.list_achievements(branch_id)
        media_service = BranchMediaService(self.db)
        media_items = await media_service.list_media(branch_id)
        doc_service = BranchDocumentService(self.db)
        documents = await doc_service.list_documents(branch_id)
        score_service = BranchHeritageScoreService(self.db)
        score = await score_service.get_score(branch_id)

        migration_summary = self._build_migration_summary(migrations)

        return {
            "branch": enriched,
            "member_count": enriched["member_count"],
            "timeline_count": len(timeline_events),
            "migration_count": len(migrations),
            "achievement_count": len(achievements),
            "media_count": len(media_items),
            "document_count": len(documents),
            "total_score": score.total_score if score else 0,
            "recent_activity": [
                {
                    "id": e.id,
                    "branch_id": e.branch_id,
                    "title": e.title,
                    "description": e.description,
                    "event_year": e.event_year,
                    "event_type": e.event_type,
                    "created_at": e.created_at,
                }
                for e in timeline_events[-5:]
            ],
            "upcoming_events": [],
            "migration_summary": migration_summary,
            "timeline_highlights": [
                {
                    "id": e.id,
                    "branch_id": e.branch_id,
                    "title": e.title,
                    "description": e.description,
                    "event_year": e.event_year,
                    "event_type": e.event_type,
                    "created_at": e.created_at,
                }
                for e in timeline_events if event_has_year(e)
            ],
        }

    def _build_migration_summary(self, migrations: Sequence[BranchMigration]) -> dict:
        if not migrations:
            return {"origin": None, "current": None, "total_migrations": 0}
        first = migrations[0]
        last = migrations[-1]
        return {
            "origin": first.from_location,
            "current": last.to_location,
            "total_migrations": len(migrations),
        }


def event_has_year(e: BranchTimelineEvent) -> bool:
    return e.event_year is not None


# ---- Viewer-Centric Branch View ----

class ViewerBranchService(BranchBaseService):
    async def get_viewer_context(self, family_id: uuid.UUID, viewer_member_id: uuid.UUID) -> dict:
        await self._get_family(family_id)

        result = await self.db.execute(
            select(BranchMember).where(BranchMember.member_id == viewer_member_id)
        )
        viewer_memberships = result.scalars().all()

        your_branch = None
        related_branches = []
        all_branches_result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        )
        all_branches = all_branches_result.scalars().all()

        if viewer_memberships:
            primary = viewer_memberships[0]
            your_branch = await self._enrich_branch(
                next((b for b in all_branches if b.id == primary.branch_id), None)
            ) if primary else None

        related_branches_list = []
        for b in all_branches:
            if your_branch and b.id == your_branch.get("id"):
                continue
            enriched = await self._enrich_branch(b)
            related_branches_list.append(enriched)

        return {
            "your_branch": your_branch,
            "related_branches": related_branches_list[:10],
            "nearby_branches": [],
            "ancestral_branch": None,
            "descendant_branches": [],
        }
