import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import select, func, distinct
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import (
    Family, FamilyMember, FamilyStory, FamilyRecipe, FamilyTradition,
    FamilyEvent, FamilyMigration, FamilyHeirloom, FamilyBusiness,
    FamilyFestival, FamilyOccupation, ArchiveDocument, FamilyAlbum,
    AlbumItem, TimelineEvent, FamilyMilestone, EventGuest, EventArchive,
    EventMedia, BranchParticipation, CalendarEntry,
)
from app.models.family_branch import (
    FamilyBranch, BranchMember, BranchHeritageScore,
    BranchMigration as BrMigration,
)
from app.models.analytics import AnalyticsGoal, Recommendation
from app.core.exceptions import NotFoundException


class HeritageAnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_family(self, family_id: uuid.UUID) -> Family:
        from app.repositories.family import FamilyRepository
        repo = FamilyRepository(self.db)
        family = await repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")
        return family

    async def _count(self, model_cls, family_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).where(model_cls.family_id == family_id)
        )
        return result.scalar() or 0

    async def get_overview(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        photos = await self.db.execute(
            select(func.count(EventMedia.id)).where(
                EventMedia.media_type == "photo",
                EventMedia.id.isnot(None),
            )
        )
        total_event_photos = photos.scalar() or 0

        return {
            "total_members": await self._count(FamilyMember, family_id),
            "total_branches": await self._count(FamilyBranch, family_id),
            "total_stories": await self._count(FamilyStory, family_id),
            "total_recipes": await self._count(FamilyRecipe, family_id),
            "total_traditions": await self._count(FamilyTradition, family_id),
            "total_events": await self._count(FamilyEvent, family_id),
            "total_documents": await self._count(ArchiveDocument, family_id),
            "total_photos": total_event_photos,
            "total_videos": 0,
            "total_migrations": await self._count(FamilyMigration, family_id),
            "total_heirlooms": await self._count(FamilyHeirloom, family_id),
            "total_occupations": await self._count(FamilyOccupation, family_id),
            "total_businesses": await self._count(FamilyBusiness, family_id),
            "total_festivals": await self._count(FamilyFestival, family_id),
            "total_albums": await self._count(FamilyAlbum, family_id),
            "total_milestones": await self._count(FamilyMilestone, family_id),
            "total_timeline_events": await self._count(TimelineEvent, family_id),
        }

    async def get_growth(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyMember.birth_year).where(
                FamilyMember.family_id == family_id,
                FamilyMember.birth_year.isnot(None),
            )
        )
        birth_years = [row[0] for row in result.all()]

        decade_map: dict[int, int] = {}
        for year in birth_years:
            decade = (year // 10) * 10
            decade_map[decade] = decade_map.get(decade, 0) + 1

        members_per_decade = [
            {"decade": d, "count": c}
            for d, c in sorted(decade_map.items())
        ]

        return {
            "members_per_decade": members_per_decade,
            "total_members": len(birth_years),
            "branches_per_year": [],
        }

    async def get_migration_analytics(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyMigration).where(FamilyMigration.family_id == family_id)
        )
        migrations = result.scalars().all()

        origins = set()
        destinations = set()
        routes: dict[str, int] = {}
        decade_map: dict[int, int] = {}

        for m in migrations:
            if m.from_location:
                origins.add(m.from_location)
            if m.to_location:
                destinations.add(m.to_location)
            route_key = f"{m.from_location or '?'} -> {m.to_location or '?'}"
            routes[route_key] = routes.get(route_key, 0) + 1
            if m.year:
                decade = (m.year // 10) * 10
                decade_map[decade] = decade_map.get(decade, 0) + 1

        most_common = sorted(routes.items(), key=lambda x: -x[1])[:5]

        return {
            "total_migrations": len(migrations),
            "origin_locations": sorted(origins),
            "destination_locations": sorted(destinations),
            "most_common_routes": [
                {"from_location": r.split(" -> ")[0], "to_location": r.split(" -> ")[1], "count": c}
                for r, c in most_common
            ],
            "migrations_per_decade": [
                {"decade": d, "count": c}
                for d, c in sorted(decade_map.items())
            ],
        }

    async def get_preservation_score(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)

        stories_count = await self._count(FamilyStory, family_id)
        recipes_count = await self._count(FamilyRecipe, family_id)
        archives_count = await self._count(ArchiveDocument, family_id)
        traditions_count = await self._count(FamilyTradition, family_id)
        events_count = await self._count(FamilyEvent, family_id)
        migrations_count = await self._count(FamilyMigration, family_id)

        max_per_category = 20
        stories_score = min(stories_count / max_per_category, 1.0) * 20
        recipes_score = min(recipes_count / max_per_category, 1.0) * 15
        archives_score = min(archives_count / max_per_category, 1.0) * 20
        traditions_score = min(traditions_count / max_per_category, 1.0) * 15
        events_score = min(events_count / max_per_category, 1.0) * 15
        migrations_score = min(migrations_count / max_per_category, 1.0) * 15

        total_score = stories_score + recipes_score + archives_score + traditions_score + events_score + migrations_score
        max_possible = 100
        completeness_pct = round((total_score / max_possible) * 100, 1)

        return {
            "total_score": round(total_score, 1),
            "stories_score": round(stories_score, 1),
            "recipes_score": round(recipes_score, 1),
            "archives_score": round(archives_score, 1),
            "traditions_score": round(traditions_score, 1),
            "events_score": round(events_score, 1),
            "migrations_score": round(migrations_score, 1),
            "max_possible": max_possible,
            "completeness_pct": completeness_pct,
            "breakdown": {
                "stories": {"count": stories_count, "score": round(stories_score, 1), "max": 20},
                "recipes": {"count": recipes_count, "score": round(recipes_score, 1), "max": 15},
                "archives": {"count": archives_count, "score": round(archives_score, 1), "max": 20},
                "traditions": {"count": traditions_count, "score": round(traditions_score, 1), "max": 15},
                "events": {"count": events_count, "score": round(events_score, 1), "max": 15},
                "migrations": {"count": migrations_count, "score": round(migrations_score, 1), "max": 15},
            },
        }

    async def get_missing_heritage(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)

        r1 = await self.db.execute(
            select(func.count(FamilyMember.id)).where(
                FamilyMember.family_id == family_id,
                (FamilyMember.photo_url.is_(None) | (FamilyMember.photo_url == "")),
            )
        )
        members_no_photo = r1.scalar() or 0

        r2 = await self.db.execute(
            select(func.count(FamilyMember.id)).where(
                FamilyMember.family_id == family_id,
                (FamilyMember.biography.is_(None) | (FamilyMember.biography == "")),
            )
        )
        members_no_bio = r2.scalar() or 0

        r3 = await self.db.execute(
            select(func.count(FamilyBranch.id)).where(
                FamilyBranch.family_id == family_id,
                (FamilyBranch.branch_story.is_(None) | (FamilyBranch.branch_story == "")),
            )
        )
        branches_no_story = r3.scalar() or 0

        migration_count = await self._count(BrMigration, family_id) if hasattr(BrMigration, 'family_id') else 0
        branches_result = await self.db.execute(
            select(FamilyBranch.id).where(FamilyBranch.family_id == family_id)
        )
        total_branches = len(branches_result.all())
        branches_no_migration = max(0, total_branches - migration_count)

        r6 = await self.db.execute(
            select(func.count(FamilyEvent.id)).where(FamilyEvent.family_id == family_id)
        )
        total_events = r6.scalar() or 0
        r7 = await self.db.execute(
            select(func.count(EventArchive.id))
        )
        total_archived = r7.scalar() or 0
        events_no_archive = max(0, total_events - total_archived)

        r8 = await self.db.execute(
            select(func.count(ArchiveDocument.id)).where(
                ArchiveDocument.family_id == family_id,
                ArchiveDocument.tags.is_(None),
            )
        )
        docs_no_tags = r8.scalar() or 0

        items = [
            {"category": "photos", "description": "Members without photos", "count": members_no_photo, "severity": "medium"},
            {"category": "biographies", "description": "Members without biographies", "count": members_no_bio, "severity": "high"},
            {"category": "branch_stories", "description": "Branches without stories", "count": branches_no_story, "severity": "high"},
            {"category": "branch_migrations", "description": "Branches without migration records", "count": branches_no_migration, "severity": "medium"},
            {"category": "event_archives", "description": "Events without archives", "count": events_no_archive, "severity": "low"},
            {"category": "document_tags", "description": "Documents missing metadata", "count": docs_no_tags, "severity": "low"},
        ]

        return {
            "members_without_photos": members_no_photo,
            "members_without_biographies": members_no_bio,
            "branches_without_stories": branches_no_story,
            "branches_without_migrations": branches_no_migration,
            "events_without_archives": events_no_archive,
            "recipes_without_media": 0,
            "documents_missing_metadata": docs_no_tags,
            "unverified_records": 0,
            "items": items,
        }

    async def get_contributions(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)

        members_result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.family_id == family_id).limit(10)
        )
        members = members_result.scalars().all()
        top_contributors = []
        for m in members:
            name = f"{m.first_name} {m.last_name or ''}".strip()
            sc = await self.db.execute(
                select(func.count()).where(FamilyStory.storyteller_id == m.id)
            )
            s_count = sc.scalar() or 0
            if s_count > 0:
                top_contributors.append({"name": name, "stories": s_count})

        top_contributors.sort(key=lambda x: -x["stories"])

        return {
            "total_stories": await self._count(FamilyStory, family_id),
            "total_recipes": await self._count(FamilyRecipe, family_id),
            "total_events": await self._count(FamilyEvent, family_id),
            "total_documents": await self._count(ArchiveDocument, family_id),
            "total_photos": 0,
            "total_migrations": await self._count(FamilyMigration, family_id),
            "total_traditions": await self._count(FamilyTradition, family_id),
            "top_contributors": top_contributors[:5],
        }

    async def get_branch_analytics(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.family_id == family_id)
        )
        branches = result.scalars().all()

        branch_items = []
        for b in branches:
            member_count_result = await self.db.execute(
                select(func.count(BranchMember.id)).where(BranchMember.branch_id == b.id)
            )
            member_count = member_count_result.scalar() or 0
            score_result = await self.db.execute(
                select(BranchHeritageScore.total_score).where(BranchHeritageScore.branch_id == b.id)
            )
            score_row = score_result.first()
            heritage_score = score_row[0] if score_row else 0
            branch_items.append({
                "branch_id": b.id,
                "branch_name": b.branch_name,
                "member_count": member_count,
                "story_count": 0,
                "heritage_score": heritage_score,
                "founding_date": b.founding_date,
            })

        largest = max(branch_items, key=lambda x: x["member_count"]) if branch_items else None
        oldest = min(branch_items, key=lambda x: x.get("founding_date") or "9999") if branch_items else None
        most_active = max(branch_items, key=lambda x: x["heritage_score"]) if branch_items else None

        return {
            "largest_branch": largest,
            "oldest_branch": oldest,
            "most_active_branch": most_active,
            "most_preserved_branch": most_active,
            "most_documented_branch": most_active,
            "total_branches": len(branch_items),
            "branches": branch_items,
        }

    async def get_timeline_analytics(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)

        r1 = await self.db.execute(
            select(FamilyMember.birth_year).where(
                FamilyMember.family_id == family_id,
                FamilyMember.birth_year.isnot(None),
            )
        )
        birth_decades: dict[int, int] = {}
        for row in r1.all():
            year = row[0]
            decade = (year // 10) * 10
            birth_decades[decade] = birth_decades.get(decade, 0) + 1

        r2 = await self.db.execute(
            select(FamilyEvent.event_year).where(
                FamilyEvent.family_id == family_id,
                FamilyEvent.event_year.isnot(None),
            )
        )
        event_decades: dict[int, int] = {}
        for row in r2.all():
            year = row[0]
            decade = (year // 10) * 10
            event_decades[decade] = event_decades.get(decade, 0) + 1

        r3 = await self.db.execute(
            select(FamilyMigration).where(FamilyMigration.family_id == family_id)
        )
        mig_decades: dict[int, int] = {}
        for m in r3.scalars().all():
            if m.year:
                decade = (m.year // 10) * 10
                mig_decades[decade] = mig_decades.get(decade, 0) + 1

        return {
            "births_per_decade": [{"decade": d, "count": c} for d, c in sorted(birth_decades.items())],
            "events_per_decade": [{"decade": d, "count": c} for d, c in sorted(event_decades.items())],
            "migrations_per_decade": [{"decade": d, "count": c} for d, c in sorted(mig_decades.items())],
            "total_births": sum(birth_decades.values()),
            "total_events": sum(event_decades.values()),
        }

    async def get_archive_health(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        total_docs = await self._count(ArchiveDocument, family_id)

        r1 = await self.db.execute(
            select(func.count(ArchiveDocument.id)).where(
                ArchiveDocument.family_id == family_id,
                ArchiveDocument.tags.is_(None),
            )
        )
        no_tags = r1.scalar() or 0

        r2 = await self.db.execute(
            select(func.count(ArchiveDocument.id)).where(
                ArchiveDocument.family_id == family_id,
                ArchiveDocument.tags.isnot(None),
            )
        )
        tagged = r2.scalar() or 0

        r3 = await self.db.execute(
            select(ArchiveDocument.document_type, func.count(ArchiveDocument.id))
            .where(ArchiveDocument.family_id == family_id)
            .group_by(ArchiveDocument.document_type)
        )
        by_type = {row[0]: row[1] for row in r3.all()}

        completeness = 0.0
        if total_docs > 0:
            completeness = round((tagged / total_docs) * 100, 1)

        return {
            "total_documents": total_docs,
            "documents_missing_metadata": no_tags,
            "unverified_records": 0,
            "tagged_records": tagged,
            "documents_by_type": by_type,
            "completeness_pct": completeness,
        }

    async def get_event_analytics(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyEvent).where(FamilyEvent.family_id == family_id)
        )
        events = result.scalars().all()
        by_type: dict[str, int] = {}
        year_decades: dict[int, int] = {}
        reunion_count = 0
        for e in events:
            et = e.event_type or "unknown"
            by_type[et] = by_type.get(et, 0) + 1
            if e.event_year:
                decade = (e.event_year // 10) * 10
                year_decades[decade] = year_decades.get(decade, 0) + 1
            if e.is_reunion:
                reunion_count += 1

        return {
            "total_events": len(events),
            "events_by_type": by_type,
            "reunion_count": reunion_count,
            "events_per_year": [{"decade": d, "count": c} for d, c in sorted(year_decades.items())],
        }

    async def get_tradition_analytics(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyTradition).where(FamilyTradition.family_id == family_id)
        )
        traditions = result.scalars().all()
        by_category: dict[str, int] = {}
        with_media = 0
        for t in traditions:
            cat = t.category or "uncategorized"
            by_category[cat] = by_category.get(cat, 0) + 1
            if t.media_urls:
                with_media += 1

        return {
            "total_traditions": len(traditions),
            "traditions_with_media": with_media,
            "traditions_without_media": len(traditions) - with_media,
            "traditions_by_category": by_category,
        }

    async def get_geography(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        cities = set()
        result = await self.db.execute(
            select(FamilyMigration).where(FamilyMigration.family_id == family_id)
        )
        for m in result.scalars().all():
            if m.from_location:
                cities.add(m.from_location)
            if m.to_location:
                cities.add(m.to_location)
        branch_result = await self.db.execute(
            select(FamilyBranch.location).where(
                FamilyBranch.family_id == family_id,
                FamilyBranch.location.isnot(None),
            )
        )
        for row in branch_result.all():
            if row[0]:
                cities.add(row[0])

        return {
            "cities_represented": sorted(cities),
            "states_represented": [],
            "countries_represented": [],
            "total_locations": len(cities),
            "migration_spread": {},
        }

    async def get_member_engagement(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        total_members = await self._count(FamilyMember, family_id)
        r1 = await self.db.execute(
            select(func.count(distinct(FamilyStory.storyteller_id)))
            .where(FamilyStory.family_id == family_id)
        )
        members_with_stories = r1.scalar() or 0
        return {
            "total_members": total_members,
            "members_with_stories": members_with_stories,
            "members_with_recipes": 0,
            "members_with_contributions": members_with_stories,
        }

    # ---- Goals ----

    async def list_goals(self, family_id: uuid.UUID) -> list[dict]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(AnalyticsGoal).where(AnalyticsGoal.family_id == family_id)
            .order_by(AnalyticsGoal.created_at.desc())
        )
        goals = result.scalars().all()
        return [self._goal_to_dict(g) for g in goals]

    def _goal_to_dict(self, g: AnalyticsGoal) -> dict:
        progress = 0.0
        if g.target_value > 0:
            progress = round((g.current_value / g.target_value) * 100, 1)
        return {
            "id": g.id,
            "family_id": g.family_id,
            "title": g.title,
            "description": g.description,
            "goal_type": g.goal_type,
            "target_value": g.target_value,
            "current_value": g.current_value,
            "unit": g.unit,
            "status": g.status,
            "progress_pct": progress,
            "created_by": g.created_by,
            "created_at": g.created_at,
            "updated_at": g.updated_at,
        }

    async def create_goal(self, family_id: uuid.UUID, payload: Any, actor: str) -> dict:
        await self._get_family(family_id)
        goal = AnalyticsGoal(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            description=payload.description,
            goal_type=payload.goal_type,
            target_value=payload.target_value or 0,
            unit=payload.unit,
            created_by=actor,
        )
        self.db.add(goal)
        await self.db.commit()
        await self.db.refresh(goal)
        return self._goal_to_dict(goal)

    async def update_goal(self, goal_id: uuid.UUID, payload: Any) -> dict:
        result = await self.db.execute(select(AnalyticsGoal).where(AnalyticsGoal.id == goal_id))
        goal = result.scalars().first()
        if not goal:
            raise NotFoundException("Goal not found")
        if payload.title is not None:
            goal.title = payload.title
        if payload.description is not None:
            goal.description = payload.description
        if payload.target_value is not None:
            goal.target_value = payload.target_value
        if payload.current_value is not None:
            goal.current_value = payload.current_value
        if payload.status is not None:
            goal.status = payload.status
        await self.db.commit()
        await self.db.refresh(goal)
        return self._goal_to_dict(goal)

    async def delete_goal(self, goal_id: uuid.UUID) -> None:
        result = await self.db.execute(select(AnalyticsGoal).where(AnalyticsGoal.id == goal_id))
        goal = result.scalars().first()
        if not goal:
            raise NotFoundException("Goal not found")
        await self.db.delete(goal)
        await self.db.commit()

    # ---- Recommendations (rule-based) ----

    async def generate_recommendations(self, family_id: uuid.UUID) -> list[dict]:
        await self._get_family(family_id)
        missing = await self.get_missing_heritage(family_id)
        recs = []

        if missing["members_without_photos"] > 0:
            recs.append(self._make_rec(family_id, "Add photos to family members",
                         f"{missing['members_without_photos']} members have no photos. Adding photos helps preserve visual history.",
                         "photos", "medium"))
        if missing["members_without_biographies"] > 0:
            recs.append(self._make_rec(family_id, "Write biographies for senior members",
                         f"{missing['members_without_biographies']} members are missing biographies. Record their life stories before they are lost.",
                         "biographies", "high"))
        if missing["branches_without_stories"] > 0:
            recs.append(self._make_rec(family_id, "Document branch histories",
                         f"{missing['branches_without_stories']} branches have no story. Every branch has a unique origin worth recording.",
                         "branch_stories", "high"))
        if missing["branches_without_migrations"] > 0:
            recs.append(self._make_rec(family_id, "Record branch migration histories",
                         f"{missing['branches_without_migrations']} branches are missing migration records. Document how each branch moved.",
                         "branch_migrations", "medium"))
        if missing["events_without_archives"] > 0:
            recs.append(self._make_rec(family_id, "Archive past events",
                         f"{missing['events_without_archives']} events have no archive. Archiving preserves event memories for future generations.",
                         "event_archives", "low"))

        traditions_total = await self._count(FamilyTradition, family_id)
        if traditions_total == 0:
            recs.append(self._make_rec(family_id, "Document family traditions",
                         "No traditions documented. Traditions are the heart of family culture.",
                         "traditions", "high"))

        overview = await self.get_overview(family_id)
        if overview["total_branches"] == 0:
            recs.append(self._make_rec(family_id, "Create family branches",
                         "No branches created. Branches help organize your family tree by lineage groups.",
                         "branches", "high"))

        return recs

    def _make_rec(self, family_id: uuid.UUID, title: str, desc: str, category: str, priority: str) -> dict:
        return {
            "id": uuid.uuid4(),
            "family_id": family_id,
            "branch_id": None,
            "title": title,
            "description": desc,
            "category": category,
            "priority": priority,
            "status": "open",
            "created_at": datetime.now(timezone.utc),
            "resolved_at": None,
            "branch_name": None,
        }

    async def list_recommendations(self, family_id: uuid.UUID) -> list[dict]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(Recommendation).where(Recommendation.family_id == family_id)
            .order_by(Recommendation.created_at.desc())
        )
        recs = result.scalars().all()
        return [self._rec_to_dict(r) for r in recs]

    def _rec_to_dict(self, r: Recommendation) -> dict:
        return {
            "id": r.id,
            "family_id": r.family_id,
            "branch_id": r.branch_id,
            "title": r.title,
            "description": r.description,
            "category": r.category,
            "priority": r.priority,
            "status": r.status,
            "created_at": r.created_at,
            "resolved_at": r.resolved_at,
            "branch_name": None,
        }

    # ---- Viewer-Centric Dashboard ----

    async def get_viewer_dashboard(self, family_id: uuid.UUID, viewer_member_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        member_result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.id == viewer_member_id)
        )
        member = member_result.scalars().first()

        branch_name = None
        if member:
            bm_result = await self.db.execute(
                select(FamilyBranch.branch_name)
                .join(BranchMember, BranchMember.branch_id == FamilyBranch.id)
                .where(BranchMember.member_id == viewer_member_id)
            )
            bm_row = bm_result.first()
            if bm_row:
                branch_name = bm_row[0]

        sc = await self.db.execute(
            select(func.count()).where(FamilyStory.storyteller_id == viewer_member_id)
        ) if member else (await self.db.execute(select(func.count().label("c"))))
        stories = sc.scalar() or 0

        return {
            "your_branch_name": branch_name,
            "your_stories": stories,
            "your_recipes": 0,
            "your_events": 0,
            "your_documents": 0,
            "your_contributions": stories,
            "your_heritage_impact": stories,
        }

    # ---- Aggregate Full Analytics ----

    async def get_full_analytics(self, family_id: uuid.UUID) -> dict:
        overview = await self.get_overview(family_id)
        growth = await self.get_growth(family_id)
        migration = await self.get_migration_analytics(family_id)
        preservation = await self.get_preservation_score(family_id)
        missing = await self.get_missing_heritage(family_id)
        contributions = await self.get_contributions(family_id)
        branch_analytics = await self.get_branch_analytics(family_id)
        timeline = await self.get_timeline_analytics(family_id)
        archive_health = await self.get_archive_health(family_id)
        event_analytics = await self.get_event_analytics(family_id)
        tradition_analytics = await self.get_tradition_analytics(family_id)
        geography = await self.get_geography(family_id)
        engagement = await self.get_member_engagement(family_id)
        goals = await self.list_goals(family_id)
        recommendations = await self.generate_recommendations(family_id)

        return {
            "overview": overview,
            "growth": growth,
            "migration": migration,
            "preservation": preservation,
            "missing_heritage": missing,
            "contributions": contributions,
            "branch_analytics": branch_analytics,
            "timeline": timeline,
            "archive_health": archive_health,
            "event_analytics": event_analytics,
            "tradition_analytics": tradition_analytics,
            "geography": geography,
            "member_engagement": engagement,
            "goals": goals,
            "recommendations": recommendations,
        }
