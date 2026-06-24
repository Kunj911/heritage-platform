import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import (
    Family, FamilyMember, FamilyStory, FamilyTradition,
    FamilyMigration, FamilyRecipe, FamilyBusiness,
    FamilyEvent, TimelineEvent, FamilyMilestone,
)
from app.models.family_tree import Person
from app.models.family_branch import FamilyBranch
from app.services.viewer_relationships import ViewerRelationshipService
from app.core.exceptions import NotFoundException


class HeritageBaseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_family(self, family_id: uuid.UUID) -> Family:
        result = await self.db.execute(select(Family).where(Family.id == family_id))
        family = result.scalars().first()
        if not family:
            raise NotFoundException("Family not found")
        return family


class TimelineEventService(HeritageBaseService):
    async def create_event(self, family_id: uuid.UUID, payload: Any, actor: str) -> TimelineEvent:
        await self._get_family(family_id)
        event = TimelineEvent(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            description=payload.description,
            event_type=payload.event_type,
            event_date=payload.event_date,
            event_year=payload.event_year,
            is_highlighted=payload.is_highlighted,
            latitude=payload.latitude,
            longitude=payload.longitude,
            location_metadata=payload.location_metadata,
            linked_members=payload.linked_members,
            linked_stories=payload.linked_stories,
            linked_recipes=payload.linked_recipes,
            linked_documents=payload.linked_documents,
            linked_traditions=payload.linked_traditions,
            linked_businesses=payload.linked_businesses,
            linked_heirlooms=payload.linked_heirlooms,
            linked_events=payload.linked_events,
            linked_media=payload.linked_media,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(event)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def get_event(self, event_id: uuid.UUID) -> TimelineEvent:
        result = await self.db.execute(select(TimelineEvent).where(TimelineEvent.id == event_id))
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Timeline event not found")
        return event

    async def update_event(self, event_id: uuid.UUID, payload: Any) -> TimelineEvent:
        result = await self.db.execute(select(TimelineEvent).where(TimelineEvent.id == event_id))
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Timeline event not found")

        for field in ["title", "description", "event_type", "event_date", "event_year",
                       "is_highlighted", "latitude", "longitude", "location_metadata",
                       "linked_members", "linked_stories", "linked_recipes",
                       "linked_documents", "linked_traditions", "linked_businesses",
                       "linked_heirlooms", "linked_events", "linked_media"]:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(event, field, val)

        event.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def delete_event(self, event_id: uuid.UUID) -> None:
        result = await self.db.execute(select(TimelineEvent).where(TimelineEvent.id == event_id))
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Timeline event not found")
        await self.db.delete(event)
        await self.db.commit()


class TimelineQueryService(HeritageBaseService):
    async def _fetch_timeline_events(
        self, family_id: uuid.UUID, event_type: Optional[str] = None,
        year: Optional[int] = None, decade: Optional[int] = None,
        member_id: Optional[str] = None, limit: int = 200,
    ) -> Sequence[TimelineEvent]:
        stmt = select(TimelineEvent).where(TimelineEvent.family_id == family_id)
        if event_type:
            stmt = stmt.where(TimelineEvent.event_type == event_type)
        if year:
            stmt = stmt.where(TimelineEvent.event_year == year)
        if decade:
            stmt = stmt.where(
                TimelineEvent.event_year.between(decade, decade + 9)
            )
        if member_id:
            stmt = stmt.where(
                TimelineEvent.linked_members.any(member_id)
            )
        stmt = stmt.order_by(TimelineEvent.event_year.nulls_last(), TimelineEvent.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def _fetch_auto_entries(
        self, family_id: uuid.UUID, member_id: Optional[str] = None,
        limit: int = 200,
    ) -> list[dict]:
        entries = []

        if not member_id:
            sr = await self.db.execute(
                select(FamilyStory).where(FamilyStory.family_id == family_id).order_by(FamilyStory.created_at.desc()).limit(limit)
            )
            for s in sr.scalars().all():
                entries.append({
                    "id": s.id, "title": s.title, "description": s.narrative,
                    "event_type": "story", "event_date": None,
                    "event_year": None, "is_highlighted": s.is_featured or False,
                    "source": "story",
                    "linked_members": [str(s.storyteller_id)] if s.storyteller_id else [],
                    "linked_stories": [str(s.id)],
                    "created_at": s.created_at,
                })

            mr = await self.db.execute(
                select(FamilyMigration).where(FamilyMigration.family_id == family_id).order_by(FamilyMigration.year).limit(limit)
            )
            for m in mr.scalars().all():
                title = m.migration_title or f"Migration from {m.from_location} to {m.to_location}"
                entries.append({
                    "id": m.id, "title": title, "description": m.story,
                    "event_type": "migration", "event_date": str(m.year) if m.year else None,
                    "event_year": m.year, "is_highlighted": False,
                    "source": "migration",
                    "linked_members": [str(m.person_id)] if m.person_id else [],
                    "created_at": m.created_at,
                })

            br = await self.db.execute(
                select(FamilyBusiness).where(FamilyBusiness.family_id == family_id).order_by(FamilyBusiness.founded_date).limit(limit)
            )
            for b in br.scalars().all():
                year = None
                if b.founded_date:
                    try:
                        year = int(b.founded_date[:4])
                    except (ValueError, TypeError):
                        pass
                entries.append({
                    "id": b.id, "title": f"{b.business_name} Founded", "description": b.history,
                    "event_type": "business", "event_date": b.founded_date,
                    "event_year": year, "is_highlighted": False,
                    "source": "business",
                    "linked_businesses": [str(b.id)],
                    "created_at": b.created_at,
                })

            er = await self.db.execute(
                select(FamilyEvent).where(FamilyEvent.family_id == family_id).order_by(FamilyEvent.event_year).limit(limit)
            )
            for e in er.scalars().all():
                entries.append({
                    "id": e.id, "title": e.title, "description": e.description,
                    "event_type": e.event_type or "family_event", "event_date": e.event_date,
                    "event_year": e.event_year, "is_highlighted": False,
                    "source": "event",
                    "linked_members": e.associated_members or [],
                    "linked_events": [str(e.id)],
                    "created_at": e.created_at,
                })

            rr = await self.db.execute(
                select(FamilyRecipe).where(FamilyRecipe.family_id == family_id).order_by(FamilyRecipe.created_at.desc()).limit(limit)
            )
            for r in rr.scalars().all():
                title = r.title or r.name or "Family Recipe"
                entries.append({
                    "id": r.id, "title": title, "description": r.description,
                    "event_type": "recipe", "event_date": None,
                    "event_year": None, "is_highlighted": r.is_featured if hasattr(r, 'is_featured') else False,
                    "source": "recipe",
                    "linked_recipes": [str(r.id)],
                    "created_at": r.created_at,
                })

        else:
            fmr = await self.db.execute(
                select(FamilyMember).where(FamilyMember.id == member_id)
            )
            fm = fmr.scalars().first()
            if fm:
                if fm.birth_year:
                    entries.append({
                        "id": fm.id, "title": f"{fm.first_name} {fm.last_name or ''} Born",
                        "description": None, "event_type": "birth",
                        "event_date": str(fm.birth_year), "event_year": fm.birth_year,
                        "is_highlighted": True, "source": "member",
                        "linked_members": [member_id],
                        "created_at": fm.created_at,
                    })
                if fm.death_year:
                    entries.append({
                        "id": fm.id, "title": f"{fm.first_name} {fm.last_name or ''} Passed Away",
                        "description": None, "event_type": "death",
                        "event_date": str(fm.death_year), "event_year": fm.death_year,
                        "is_highlighted": True, "source": "member",
                        "linked_members": [member_id],
                        "created_at": fm.created_at,
                    })

                sr = await self.db.execute(
                    select(FamilyStory).where(
                        FamilyStory.family_id == family_id,
                        or_(FamilyStory.storyteller_id == fm.id, FamilyStory.author_member_id == fm.id)
                    ).limit(limit)
                )
                for s in sr.scalars().all():
                    entries.append({
                        "id": s.id, "title": s.title, "description": s.narrative,
                        "event_type": "story", "event_date": None,
                        "event_year": None, "is_highlighted": s.is_featured or False,
                        "source": "story", "linked_members": [member_id],
                        "linked_stories": [str(s.id)],
                        "created_at": s.created_at,
                    })

        return entries

    async def _enrich_with_relationship(
        self, entries: list[dict], family_id: uuid.UUID, viewer_person: Optional[Person]
    ) -> list[dict]:
        if not viewer_person:
            for e in entries:
                e["created_by_relationship"] = None
            return entries

        enriched = []
        for e in entries:
            e["created_by_relationship"] = None
            members = e.get("linked_members") or []
            if members:
                first_member_id = members[0]
                try:
                    mid = uuid.UUID(str(first_member_id))
                    fmr = await self.db.execute(
                        select(FamilyMember).where(FamilyMember.id == mid)
                    )
                    fm = fmr.scalars().first()
                    if fm and fm.user_id:
                        pr = await self.db.execute(
                            select(Person).where(Person.user_id == fm.user_id, Person.family_id == family_id)
                        )
                        p = pr.scalars().first()
                        if p and p.id != viewer_person.id:
                            vs = ViewerRelationshipService(self.db)
                            rel = await vs.get_relationship(viewer_person.id, p.id, family_id)
                            if rel:
                                e["created_by_relationship"] = rel.get("relationship")
                except (ValueError, Exception):
                    pass
            enriched.append(e)
        return enriched

    async def get_master_timeline(
        self, family_id: uuid.UUID, event_type: Optional[str] = None,
        year: Optional[int] = None, decade: Optional[int] = None,
        viewer_person: Optional[Person] = None,
    ) -> dict:
        await self._get_family(family_id)
        events = await self._fetch_timeline_events(family_id, event_type=event_type, year=year, decade=decade)
        auto_entries = await self._fetch_auto_entries(family_id)
        combined = []
        for e in events:
            combined.append({
                "id": e.id, "title": e.title, "description": e.description,
                "event_type": e.event_type, "event_date": e.event_date,
                "event_year": e.event_year, "is_highlighted": e.is_highlighted,
                "source": "timeline", "source_id": str(e.id),
                "linked_members": e.linked_members,
                "linked_stories": e.linked_stories,
                "linked_recipes": e.linked_recipes,
                "linked_documents": e.linked_documents,
                "linked_traditions": e.linked_traditions,
                "linked_businesses": e.linked_businesses,
                "linked_heirlooms": e.linked_heirlooms,
                "linked_events": e.linked_events,
                "linked_media": e.linked_media,
                "created_by": e.created_by,
                "created_by_relationship": None,
                "created_at": e.created_at,
            })
        for a in auto_entries:
            combined.append(a)
        combined.sort(key=lambda x: (
            x.get("event_year") or 9999,
            x.get("created_at") or datetime.min,
        ))

        combined = await self._enrich_with_relationship(combined, family_id, viewer_person)

        decades_set = set()
        event_types_set = set()
        for e in combined:
            if e.get("event_year"):
                decades_set.add((e["event_year"] // 10) * 10)
            event_types_set.add(e.get("event_type", "other"))

        return {
            "entries": combined,
            "total": len(combined),
            "decades": sorted(str(d) for d in decades_set),
            "event_types": sorted(event_types_set),
        }

    async def get_life_journey(
        self, member_id: uuid.UUID, family_id: uuid.UUID, viewer_person: Optional[Person] = None,
    ) -> dict:
        fmr = await self.db.execute(
            select(FamilyMember).where(FamilyMember.id == member_id, FamilyMember.family_id == family_id)
        )
        fm = fmr.scalars().first()
        if not fm:
            raise NotFoundException("Family member not found")

        member_str = str(member_id)
        events = await self._fetch_timeline_events(
            family_id, member_id=member_str
        )
        auto_entries = await self._fetch_auto_entries(family_id, member_id=member_str)

        combined = []
        for e in events:
            combined.append({
                "id": e.id, "title": e.title, "description": e.description,
                "event_type": e.event_type, "event_date": e.event_date,
                "event_year": e.event_year, "is_highlighted": e.is_highlighted,
                "source": "timeline", "source_id": str(e.id),
                "linked_members": e.linked_members,
                "linked_stories": e.linked_stories,
                "linked_recipes": e.linked_recipes,
                "linked_documents": e.linked_documents,
                "linked_traditions": e.linked_traditions,
                "linked_businesses": e.linked_businesses,
                "linked_heirlooms": e.linked_heirlooms,
                "linked_events": e.linked_events,
                "linked_media": e.linked_media,
                "created_by": e.created_by,
                "created_by_relationship": None,
                "created_at": e.created_at,
            })
        for a in auto_entries:
            combined.append(a)
        combined.sort(key=lambda x: (
            x.get("event_year") or 9999,
            x.get("created_at") or datetime.min,
        ))

        combined = await self._enrich_with_relationship(combined, family_id, viewer_person)

        return {
            "member_name": f"{fm.first_name} {fm.last_name or ''}".strip(),
            "member_id": member_id,
            "entries": combined,
        }

    async def get_branch_timeline(
        self, branch_id: uuid.UUID, family_id: uuid.UUID, viewer_person: Optional[Person] = None,
    ) -> dict:
        from app.models.family_branch import FamilyBranch
        br = await self.db.execute(
            select(FamilyBranch).where(FamilyBranch.id == branch_id, FamilyBranch.family_id == family_id)
        )
        branch = br.scalars().first()
        if not branch:
            raise NotFoundException("Family branch not found")

        events = await self._fetch_timeline_events(family_id)
        combined = []
        for e in events:
            combined.append({
                "id": e.id, "title": e.title, "description": e.description,
                "event_type": e.event_type, "event_date": e.event_date,
                "event_year": e.event_year, "is_highlighted": e.is_highlighted,
                "source": "timeline", "source_id": str(e.id),
                "linked_members": e.linked_members,
                "linked_stories": e.linked_stories,
                "linked_recipes": e.linked_recipes,
                "linked_documents": e.linked_documents,
                "linked_traditions": e.linked_traditions,
                "linked_businesses": e.linked_businesses,
                "linked_heirlooms": e.linked_heirlooms,
                "linked_events": e.linked_events,
                "linked_media": e.linked_media,
                "created_by": e.created_by,
                "created_by_relationship": None,
                "created_at": e.created_at,
            })
        combined.sort(key=lambda x: (
            x.get("event_year") or 9999,
            x.get("created_at") or datetime.min,
        ))
        combined = await self._enrich_with_relationship(combined, family_id, viewer_person)

        return {
            "branch_name": branch.branch_name,
            "branch_id": branch.id,
            "entries": combined,
        }

    async def get_family_growth(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        mr = await self.db.execute(
            select(FamilyMember.birth_year).where(
                FamilyMember.family_id == family_id,
                FamilyMember.birth_year.isnot(None),
            ).order_by(FamilyMember.birth_year)
        )
        birth_years = [r[0] for r in mr.fetchall()]

        min_year = min(birth_years) if birth_years else datetime.now(timezone.utc).year - 100
        max_year = datetime.now(timezone.utc).year

        growth = []
        running = 0
        for y in range(min_year, max_year + 1, 10):
            decade_count = sum(1 for by in birth_years if by <= y)
            running = decade_count
            growth.append({"year": y, "member_count": running})

        return {"growth": growth}

    async def get_milestones(self, family_id: uuid.UUID) -> Sequence[FamilyMilestone]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyMilestone).where(FamilyMilestone.family_id == family_id).order_by(FamilyMilestone.year.nulls_last(), FamilyMilestone.created_at.desc())
        )
        return result.scalars().all()

    async def search_timeline(self, family_id: uuid.UUID, query: str) -> list[dict]:
        q = query.lower()
        events = await self._fetch_timeline_events(family_id)
        auto_entries = await self._fetch_auto_entries(family_id)
        combined = []
        for e in events:
            combined.append({
                "id": e.id, "title": e.title, "description": e.description,
                "event_type": e.event_type, "event_date": e.event_date,
                "event_year": e.event_year, "is_highlighted": e.is_highlighted,
                "source": "timeline",
                "linked_members": e.linked_members,
                "created_at": e.created_at,
            })
        for a in auto_entries:
            combined.append(a)

        results = []
        for e in combined:
            if q in (e.get("title") or "").lower():
                results.append(e)
                continue
            if q in (e.get("description") or "").lower():
                results.append(e)
                continue
            if q in (e.get("event_type") or "").lower():
                results.append(e)
                continue
            if q in str(e.get("event_year") or ""):
                results.append(e)
                continue
            members = e.get("linked_members") or []
            for m in members:
                if q in str(m).lower():
                    results.append(e)
                    break

        return results

    async def get_dashboard_widget(self, family_id: uuid.UUID, viewer_person: Optional[Person] = None) -> dict:
        await self._get_family(family_id)
        today = datetime.now(timezone.utc)

        # Recent additions
        recent = await self._fetch_timeline_events(family_id, limit=5)
        recent_entries = []
        for e in recent:
            recent_entries.append({
                "id": e.id, "title": e.title, "description": e.description,
                "event_type": e.event_type, "event_date": e.event_date,
                "event_year": e.event_year, "is_highlighted": e.is_highlighted,
                "source": "timeline",
                "created_at": e.created_at,
            })

        # This day in family history
        this_day_entries = []
        td_month = today.month
        td_day = today.day
        all_events = await self._fetch_timeline_events(family_id)
        for e in all_events:
            if e.event_date:
                try:
                    parts = e.event_date.split("-")
                    if len(parts) >= 2 and int(parts[1]) == td_month and int(parts[2]) == td_day:
                        this_day_entries.append({
                            "id": e.id, "title": e.title, "description": e.description,
                            "event_type": e.event_type, "event_date": e.event_date,
                            "event_year": e.event_year, "is_highlighted": e.is_highlighted,
                            "source": "timeline",
                            "created_at": e.created_at,
                        })
                except (ValueError, IndexError):
                    pass

        return {
            "recent_additions": recent_entries,
            "upcoming_anniversaries": [],
            "this_day": this_day_entries,
            "recent_contributions": recent_entries,
        }


class FamilyMilestoneService(HeritageBaseService):
    async def create_milestone(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyMilestone:
        await self._get_family(family_id)
        milestone = FamilyMilestone(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            description=payload.description,
            milestone_type=payload.milestone_type,
            year=payload.year,
            is_highlighted=payload.is_highlighted,
            linked_event_id=payload.linked_event_id,
            linked_members=payload.linked_members,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(milestone)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(milestone)
        return milestone

    async def update_milestone(self, milestone_id: uuid.UUID, payload: Any) -> FamilyMilestone:
        result = await self.db.execute(select(FamilyMilestone).where(FamilyMilestone.id == milestone_id))
        milestone = result.scalars().first()
        if not milestone:
            raise NotFoundException("Milestone not found")

        if payload.title is not None:
            milestone.title = payload.title
        if payload.description is not None:
            milestone.description = payload.description
        if payload.milestone_type is not None:
            milestone.milestone_type = payload.milestone_type
        if payload.year is not None:
            milestone.year = payload.year
        if payload.is_highlighted is not None:
            milestone.is_highlighted = payload.is_highlighted
        if payload.linked_event_id is not None:
            milestone.linked_event_id = payload.linked_event_id
        if payload.linked_members is not None:
            milestone.linked_members = payload.linked_members

        milestone.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(milestone)
        return milestone

    async def delete_milestone(self, milestone_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyMilestone).where(FamilyMilestone.id == milestone_id))
        milestone = result.scalars().first()
        if not milestone:
            raise NotFoundException("Milestone not found")
        await self.db.delete(milestone)
        await self.db.commit()
