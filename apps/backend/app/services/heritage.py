import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import (
    Family,
    FamilyMember,
    FamilyStory,
    FamilyTradition,
    FamilyFestival,
    FamilyHeirloom,
    FamilyBusiness,
    FamilyEvent,
    ArchiveDocument,
    FamilyAlbum,
    AlbumItem,
)
from app.models.family_tree import Person
from app.services.viewer_relationships import ViewerRelationshipService
from app.core.exceptions import NotFoundException


class HeritageBaseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_family(self, family_id: uuid.UUID) -> Family:
        from app.repositories.family import FamilyRepository
        repo = FamilyRepository(self.db)
        family = await repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")
        return family


# ---- Stories ----

class GetFamilyStoriesService(HeritageBaseService):
    async def get_stories(self, family_id: uuid.UUID, story_type: Optional[str] = None) -> Sequence[FamilyStory]:
        await self._get_family(family_id)
        stmt = select(FamilyStory).where(FamilyStory.family_id == family_id)
        if story_type:
            stmt = stmt.where(FamilyStory.story_type == story_type)
        stmt = stmt.order_by(FamilyStory.is_featured.desc(), FamilyStory.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_featured_stories(self, family_id: uuid.UUID) -> Sequence[FamilyStory]:
        await self._get_family(family_id)
        stmt = select(FamilyStory).where(
            FamilyStory.family_id == family_id,
            FamilyStory.is_featured == True,
        ).order_by(FamilyStory.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_story(self, story_id: uuid.UUID) -> FamilyStory:
        result = await self.db.execute(select(FamilyStory).where(FamilyStory.id == story_id))
        story = result.scalars().first()
        if not story:
            raise NotFoundException("Story not found")
        return story

    async def get_story_types(self, family_id: uuid.UUID) -> list[str]:
        stmt = select(FamilyStory.story_type).where(
            FamilyStory.family_id == family_id,
            FamilyStory.story_type.isnot(None),
        ).distinct()
        result = await self.db.execute(stmt)
        return [row[0] for row in result.all()]

    async def search_stories(self, family_id: uuid.UUID, query: str) -> Sequence[FamilyStory]:
        stmt = select(FamilyStory).where(
            FamilyStory.family_id == family_id,
        ).order_by(FamilyStory.created_at.desc())
        result = await self.db.execute(stmt)
        stories = result.scalars().all()
        if query:
            q = query.lower()
            stories = [s for s in stories if
                       q in (s.title or "").lower() or
                       q in (s.narrative or "").lower()]
        return stories


class CreateFamilyStoryService(HeritageBaseService):
    async def create_story(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyStory:
        await self._get_family(family_id)
        story = FamilyStory(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            narrative=payload.narrative,
            storyteller_id=payload.storyteller_id,
            story_type=payload.story_type,
            era=payload.era,
            location_id=payload.location_id,
            cover_image=payload.cover_image,
            media_urls=payload.media_urls,
            media_attachments=payload.media_attachments,
            visibility=payload.visibility or "family_only",
            is_featured=payload.is_featured or False,
            author_member_id=payload.author_member_id,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(story)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(story)
        return story


class UpdateFamilyStoryService(HeritageBaseService):
    async def update_story(self, story_id: uuid.UUID, payload: Any) -> FamilyStory:
        result = await self.db.execute(select(FamilyStory).where(FamilyStory.id == story_id))
        story = result.scalars().first()
        if not story:
            raise NotFoundException("Story not found")

        if payload.title is not None:
            story.title = payload.title
        if payload.narrative is not None:
            story.narrative = payload.narrative
        if payload.storyteller_id is not None:
            story.storyteller_id = payload.storyteller_id
        if payload.story_type is not None:
            story.story_type = payload.story_type
        if payload.era is not None:
            story.era = payload.era
        if payload.location_id is not None:
            story.location_id = payload.location_id
        if payload.cover_image is not None:
            story.cover_image = payload.cover_image
        if payload.media_urls is not None:
            story.media_urls = payload.media_urls
        if payload.media_attachments is not None:
            story.media_attachments = payload.media_attachments
        if payload.visibility is not None:
            story.visibility = payload.visibility
        if payload.is_featured is not None:
            story.is_featured = payload.is_featured
        if payload.author_member_id is not None:
            story.author_member_id = payload.author_member_id

        story.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(story)
        return story


class DeleteFamilyStoryService(HeritageBaseService):
    async def delete_story(self, story_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyStory).where(FamilyStory.id == story_id))
        story = result.scalars().first()
        if not story:
            raise NotFoundException("Story not found")
        await self.db.delete(story)
        await self.db.commit()


# ---- Traditions ----

class GetFamilyTraditionsService(HeritageBaseService):
    async def get_traditions(self, family_id: uuid.UUID, category: Optional[str] = None) -> Sequence[FamilyTradition]:
        await self._get_family(family_id)
        stmt = select(FamilyTradition).where(FamilyTradition.family_id == family_id)
        if category:
            stmt = stmt.where(FamilyTradition.category == category)
        stmt = stmt.order_by(FamilyTradition.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_tradition(self, tradition_id: uuid.UUID) -> FamilyTradition:
        result = await self.db.execute(select(FamilyTradition).where(FamilyTradition.id == tradition_id))
        tradition = result.scalars().first()
        if not tradition:
            raise NotFoundException("Tradition not found")
        return tradition


class CreateFamilyTraditionService(HeritageBaseService):
    async def create_tradition(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyTradition:
        await self._get_family(family_id)
        tradition = FamilyTradition(
            id=uuid.uuid4(),
            family_id=family_id,
            name=payload.name,
            title=payload.title,
            category=payload.category,
            description=payload.description,
            frequency=payload.frequency,
            origin_story=payload.origin_story,
            media_urls=payload.media_urls,
            associated_members=payload.associated_members,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(tradition)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(tradition)
        return tradition


class UpdateFamilyTraditionService(HeritageBaseService):
    async def update_tradition(self, tradition_id: uuid.UUID, payload: Any) -> FamilyTradition:
        result = await self.db.execute(select(FamilyTradition).where(FamilyTradition.id == tradition_id))
        tradition = result.scalars().first()
        if not tradition:
            raise NotFoundException("Tradition not found")

        if payload.name is not None:
            tradition.name = payload.name
        if payload.title is not None:
            tradition.title = payload.title
        if payload.category is not None:
            tradition.category = payload.category
        if payload.description is not None:
            tradition.description = payload.description
        if payload.frequency is not None:
            tradition.frequency = payload.frequency
        if payload.origin_story is not None:
            tradition.origin_story = payload.origin_story
        if payload.media_urls is not None:
            tradition.media_urls = payload.media_urls
        if payload.associated_members is not None:
            tradition.associated_members = payload.associated_members

        tradition.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(tradition)
        return tradition


class DeleteFamilyTraditionService(HeritageBaseService):
    async def delete_tradition(self, tradition_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyTradition).where(FamilyTradition.id == tradition_id))
        tradition = result.scalars().first()
        if not tradition:
            raise NotFoundException("Tradition not found")
        await self.db.delete(tradition)
        await self.db.commit()


# ---- Festivals ----

class FamilyFestivalService(HeritageBaseService):
    async def list_festivals(self, family_id: uuid.UUID) -> Sequence[FamilyFestival]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyFestival).where(FamilyFestival.family_id == family_id).order_by(FamilyFestival.festival_name)
        )
        return result.scalars().all()

    async def get_festival(self, festival_id: uuid.UUID) -> FamilyFestival:
        result = await self.db.execute(select(FamilyFestival).where(FamilyFestival.id == festival_id))
        festival = result.scalars().first()
        if not festival:
            raise NotFoundException("Festival not found")
        return festival

    async def create_festival(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyFestival:
        await self._get_family(family_id)
        festival = FamilyFestival(
            id=uuid.uuid4(),
            family_id=family_id,
            festival_name=payload.festival_name,
            description=payload.description,
            family_significance=payload.family_significance,
            preparation_steps=payload.preparation_steps,
            rituals=payload.rituals,
            associated_recipes=payload.associated_recipes,
            associated_stories=payload.associated_stories,
            photos=payload.photos,
            videos=payload.videos,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(festival)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(festival)
        return festival

    async def update_festival(self, festival_id: uuid.UUID, payload: Any) -> FamilyFestival:
        result = await self.db.execute(select(FamilyFestival).where(FamilyFestival.id == festival_id))
        festival = result.scalars().first()
        if not festival:
            raise NotFoundException("Festival not found")

        if payload.festival_name is not None:
            festival.festival_name = payload.festival_name
        if payload.description is not None:
            festival.description = payload.description
        if payload.family_significance is not None:
            festival.family_significance = payload.family_significance
        if payload.preparation_steps is not None:
            festival.preparation_steps = payload.preparation_steps
        if payload.rituals is not None:
            festival.rituals = payload.rituals
        if payload.associated_recipes is not None:
            festival.associated_recipes = payload.associated_recipes
        if payload.associated_stories is not None:
            festival.associated_stories = payload.associated_stories
        if payload.photos is not None:
            festival.photos = payload.photos
        if payload.videos is not None:
            festival.videos = payload.videos

        festival.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(festival)
        return festival

    async def delete_festival(self, festival_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyFestival).where(FamilyFestival.id == festival_id))
        festival = result.scalars().first()
        if not festival:
            raise NotFoundException("Festival not found")
        await self.db.delete(festival)
        await self.db.commit()


# ---- Heirlooms ----

class FamilyHeirloomService(HeritageBaseService):
    async def list_heirlooms(self, family_id: uuid.UUID) -> Sequence[FamilyHeirloom]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyHeirloom).where(FamilyHeirloom.family_id == family_id).order_by(FamilyHeirloom.created_at.desc())
        )
        return result.scalars().all()

    async def get_heirloom(self, heirloom_id: uuid.UUID) -> FamilyHeirloom:
        result = await self.db.execute(select(FamilyHeirloom).where(FamilyHeirloom.id == heirloom_id))
        heirloom = result.scalars().first()
        if not heirloom:
            raise NotFoundException("Heirloom not found")
        return heirloom

    async def create_heirloom(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyHeirloom:
        await self._get_family(family_id)
        heirloom = FamilyHeirloom(
            id=uuid.uuid4(),
            family_id=family_id,
            name=payload.name,
            description=payload.description,
            current_owner=payload.current_owner,
            historical_owner=payload.historical_owner,
            origin_date=payload.origin_date,
            media=payload.media,
            location=payload.location,
            story=payload.story,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(heirloom)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(heirloom)
        return heirloom

    async def update_heirloom(self, heirloom_id: uuid.UUID, payload: Any) -> FamilyHeirloom:
        result = await self.db.execute(select(FamilyHeirloom).where(FamilyHeirloom.id == heirloom_id))
        heirloom = result.scalars().first()
        if not heirloom:
            raise NotFoundException("Heirloom not found")

        if payload.name is not None:
            heirloom.name = payload.name
        if payload.description is not None:
            heirloom.description = payload.description
        if payload.current_owner is not None:
            heirloom.current_owner = payload.current_owner
        if payload.historical_owner is not None:
            heirloom.historical_owner = payload.historical_owner
        if payload.origin_date is not None:
            heirloom.origin_date = payload.origin_date
        if payload.media is not None:
            heirloom.media = payload.media
        if payload.location is not None:
            heirloom.location = payload.location
        if payload.story is not None:
            heirloom.story = payload.story

        heirloom.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(heirloom)
        return heirloom

    async def delete_heirloom(self, heirloom_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyHeirloom).where(FamilyHeirloom.id == heirloom_id))
        heirloom = result.scalars().first()
        if not heirloom:
            raise NotFoundException("Heirloom not found")
        await self.db.delete(heirloom)
        await self.db.commit()


# ---- Businesses ----

class FamilyBusinessService(HeritageBaseService):
    async def list_businesses(self, family_id: uuid.UUID) -> Sequence[FamilyBusiness]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyBusiness).where(FamilyBusiness.family_id == family_id).order_by(FamilyBusiness.business_name)
        )
        return result.scalars().all()

    async def get_business(self, business_id: uuid.UUID) -> FamilyBusiness:
        result = await self.db.execute(select(FamilyBusiness).where(FamilyBusiness.id == business_id))
        business = result.scalars().first()
        if not business:
            raise NotFoundException("Business not found")
        return business

    async def create_business(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyBusiness:
        await self._get_family(family_id)
        business = FamilyBusiness(
            id=uuid.uuid4(),
            family_id=family_id,
            business_name=payload.business_name,
            founder=payload.founder,
            founded_date=payload.founded_date,
            industry=payload.industry,
            history=payload.history,
            timeline=payload.timeline,
            photos=payload.photos,
            documents=payload.documents,
            achievements=payload.achievements,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(business)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(business)
        return business

    async def update_business(self, business_id: uuid.UUID, payload: Any) -> FamilyBusiness:
        result = await self.db.execute(select(FamilyBusiness).where(FamilyBusiness.id == business_id))
        business = result.scalars().first()
        if not business:
            raise NotFoundException("Business not found")

        if payload.business_name is not None:
            business.business_name = payload.business_name
        if payload.founder is not None:
            business.founder = payload.founder
        if payload.founded_date is not None:
            business.founded_date = payload.founded_date
        if payload.industry is not None:
            business.industry = payload.industry
        if payload.history is not None:
            business.history = payload.history
        if payload.timeline is not None:
            business.timeline = payload.timeline
        if payload.photos is not None:
            business.photos = payload.photos
        if payload.documents is not None:
            business.documents = payload.documents
        if payload.achievements is not None:
            business.achievements = payload.achievements

        business.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(business)
        return business

    async def delete_business(self, business_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyBusiness).where(FamilyBusiness.id == business_id))
        business = result.scalars().first()
        if not business:
            raise NotFoundException("Business not found")
        await self.db.delete(business)
        await self.db.commit()


# ---- Events (Timeline) ----

class FamilyEventService(HeritageBaseService):
    async def list_events(self, family_id: uuid.UUID) -> Sequence[FamilyEvent]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyEvent).where(FamilyEvent.family_id == family_id).order_by(FamilyEvent.event_year, FamilyEvent.event_date)
        )
        return result.scalars().all()

    async def get_event(self, event_id: uuid.UUID) -> FamilyEvent:
        result = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Event not found")
        return event

    async def create_event(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyEvent:
        await self._get_family(family_id)
        event = FamilyEvent(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            event_type=payload.event_type,
            description=payload.description,
            event_date=payload.event_date,
            event_year=payload.event_year,
            associated_members=payload.associated_members,
            photos=payload.photos,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(event)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def update_event(self, event_id: uuid.UUID, payload: Any) -> FamilyEvent:
        result = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Event not found")

        if payload.title is not None:
            event.title = payload.title
        if payload.event_type is not None:
            event.event_type = payload.event_type
        if payload.description is not None:
            event.description = payload.description
        if payload.event_date is not None:
            event.event_date = payload.event_date
        if payload.event_year is not None:
            event.event_year = payload.event_year
        if payload.associated_members is not None:
            event.associated_members = payload.associated_members
        if payload.photos is not None:
            event.photos = payload.photos

        event.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def delete_event(self, event_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        event = result.scalars().first()
        if not event:
            raise NotFoundException("Event not found")
        await self.db.delete(event)
        await self.db.commit()


# ---- Heritage Search ----

class HeritageSearchService(HeritageBaseService):
    async def search_all(self, family_id: uuid.UUID, query: str) -> dict[str, list]:
        q = query.lower()
        results = {"stories": [], "traditions": [], "festivals": [], "heirlooms": [], "businesses": [], "events": []}

        sr = await self.db.execute(
            select(FamilyStory).where(FamilyStory.family_id == family_id)
        )
        for s in sr.scalars().all():
            if q in (s.title or "").lower() or q in (s.narrative or "").lower():
                results["stories"].append({
                    "id": str(s.id), "title": s.title, "type": "story",
                    "subtitle": s.story_type or "",
                })

        tr = await self.db.execute(
            select(FamilyTradition).where(FamilyTradition.family_id == family_id)
        )
        for t in tr.scalars().all():
            if q in (t.name or "").lower() or q in (t.title or "").lower() or q in (t.description or "").lower():
                results["traditions"].append({
                    "id": str(t.id), "title": t.title or t.name, "type": "tradition",
                })

        fr = await self.db.execute(
            select(FamilyFestival).where(FamilyFestival.family_id == family_id)
        )
        for f in fr.scalars().all():
            if q in (f.festival_name or "").lower() or q in (f.description or "").lower():
                results["festivals"].append({
                    "id": str(f.id), "title": f.festival_name, "type": "festival",
                })

        hr = await self.db.execute(
            select(FamilyHeirloom).where(FamilyHeirloom.family_id == family_id)
        )
        for h in hr.scalars().all():
            if q in (h.name or "").lower() or q in (h.description or "").lower():
                results["heirlooms"].append({
                    "id": str(h.id), "title": h.name, "type": "heirloom",
                })

        br = await self.db.execute(
            select(FamilyBusiness).where(FamilyBusiness.family_id == family_id)
        )
        for b in br.scalars().all():
            if q in (b.business_name or "").lower() or q in (b.history or "").lower():
                results["businesses"].append({
                    "id": str(b.id), "title": b.business_name, "type": "business",
                })

        er = await self.db.execute(
            select(FamilyEvent).where(FamilyEvent.family_id == family_id)
        )
        for e in er.scalars().all():
            if q in (e.title or "").lower() or q in (e.description or "").lower():
                results["events"].append({
                    "id": str(e.id), "title": e.title, "type": "event",
                    "subtitle": e.event_date or str(e.event_year or ""),
                })

        return results


# ---- Heritage Dashboard ----

class HeritageDashboardService(HeritageBaseService):
    async def get_dashboard(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)

        async def count(model):
            result = await self.db.execute(
                select(func.count()).where(model.family_id == family_id)
            )
            return result.scalar() or 0

        total_stories = await count(FamilyStory)
        total_traditions = await count(FamilyTradition)
        total_festivals = await count(FamilyFestival)
        total_heirlooms = await count(FamilyHeirloom)
        total_businesses = await count(FamilyBusiness)
        total_events = await count(FamilyEvent)

        # Recipes and migrations from existing models
        from app.models.family import FamilyRecipe, FamilyMigration
        total_recipes = await count(FamilyRecipe)
        total_migrations = await count(FamilyMigration)

        # Members count
        mr = await self.db.execute(
            select(func.count(FamilyMember.id)).where(FamilyMember.family_id == family_id)
        )
        total_members = mr.scalar() or 0

        # Featured stories
        fsr = await self.db.execute(
            select(FamilyStory).where(
                FamilyStory.family_id == family_id,
                FamilyStory.is_featured == True,
            ).order_by(FamilyStory.created_at.desc()).limit(5)
        )
        featured_stories = fsr.scalars().all()

        # Recent stories
        rsr = await self.db.execute(
            select(FamilyStory).where(FamilyStory.family_id == family_id).order_by(FamilyStory.created_at.desc()).limit(5)
        )
        recent_stories = rsr.scalars().all()

        # Upcoming events (by date)
        uer = await self.db.execute(
            select(FamilyEvent).where(FamilyEvent.family_id == family_id).order_by(FamilyEvent.event_year).limit(5)
        )
        upcoming_events = uer.scalars().all()

        return {
            "total_stories": total_stories,
            "total_traditions": total_traditions,
            "total_festivals": total_festivals,
            "total_heirlooms": total_heirlooms,
            "total_businesses": total_businesses,
            "total_events": total_events,
            "total_recipes": total_recipes,
            "total_migrations": total_migrations,
            "total_members": total_members,
            "featured_stories": featured_stories,
            "recent_stories": recent_stories,
            "upcoming_events": upcoming_events,
        }


# ---- Member Contributions ----

class MemberContributionsService(HeritageBaseService):
    async def get_contributions(self, family_id: uuid.UUID) -> list[dict]:
        members_result = await self.db.execute(
            select(FamilyMember).where(FamilyMember.family_id == family_id)
        )
        members = members_result.scalars().all()

        results = []
        for member in members:
            full_name = f"{member.first_name} {member.last_name or ''}".strip()
            ms = await self.db.execute(
                select(func.count()).where(FamilyStory.storyteller_id == member.id)
            )
            stories_count = ms.scalar() or 0

            mr = await self.db.execute(
                select(func.count()).where(FamilyRecipe.created_by_member_id == member.id)
            )
            recipes_count = mr.scalar() or 0

            mt = await self.db.execute(
                select(func.count()).where(FamilyTradition.id.isnot(None)).where(FamilyTradition.created_by == member.id)
            )
            traditions_count = 0
            if member.user_id:
                traditions_count = await self._count_traditions_by_user(member.user_id, family_id)

            mm = await self.db.execute(
                select(func.count()).where(FamilyMigration.person_id == member.person_id if hasattr(member, 'person_id') else False)
            )
            migrations_count = 0

            results.append({
                "member_id": member.id,
                "full_name": full_name,
                "stories_count": stories_count,
                "recipes_count": recipes_count,
                "traditions_count": traditions_count,
                "migrations_count": migrations_count,
            })

        return results

    async def _count_traditions_by_user(self, user_id: uuid.UUID, family_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).where(
                FamilyTradition.family_id == family_id,
                FamilyTradition.created_by == str(user_id),
            )
        )
        return result.scalar() or 0


# ---- Story enrichment helper ----

async def enrich_story_with_relationship(
    story: FamilyStory,
    family_id: uuid.UUID,
    viewer_person: Optional[Person],
    db: AsyncSession,
) -> dict:
    resp = {
        "id": story.id,
        "family_id": story.family_id,
        "title": story.title,
        "narrative": story.narrative,
        "storyteller_id": story.storyteller_id,
        "story_type": story.story_type,
        "era": story.era,
        "location_id": story.location_id,
        "cover_image": story.cover_image,
        "media_urls": story.media_urls,
        "media_attachments": story.media_attachments,
        "visibility": story.visibility,
        "is_featured": story.is_featured,
        "author_member_id": story.author_member_id,
        "created_by": story.created_by,
        "created_by_relationship": None,
        "created_at": story.created_at,
        "updated_at": story.updated_at,
    }
    if viewer_person and story.author_member_id:
        fm_res = await db.execute(
            select(FamilyMember).where(FamilyMember.id == story.author_member_id)
        )
        fm = fm_res.scalars().first()
        if fm and fm.user_id:
            p_res = await db.execute(
                select(Person).where(Person.user_id == fm.user_id, Person.family_id == family_id)
            )
            p = p_res.scalars().first()
            if p and p.id != viewer_person.id:
                viewer_svc = ViewerRelationshipService(db)
                rel = await viewer_svc.get_relationship(viewer_person.id, p.id, family_id)
                if rel:
                    resp["created_by_relationship"] = rel.get("relationship")
    return resp


# ---- Archive Documents ----

class ArchiveDocumentService(HeritageBaseService):
    async def list_documents(self, family_id: uuid.UUID, document_type: Optional[str] = None) -> Sequence[ArchiveDocument]:
        await self._get_family(family_id)
        stmt = select(ArchiveDocument).where(ArchiveDocument.family_id == family_id)
        if document_type:
            stmt = stmt.where(ArchiveDocument.document_type == document_type)
        stmt = stmt.order_by(ArchiveDocument.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_document(self, document_id: uuid.UUID) -> ArchiveDocument:
        result = await self.db.execute(select(ArchiveDocument).where(ArchiveDocument.id == document_id))
        doc = result.scalars().first()
        if not doc:
            raise NotFoundException("Document not found")
        return doc

    async def create_document(self, family_id: uuid.UUID, payload: Any, actor: str) -> ArchiveDocument:
        await self._get_family(family_id)
        doc = ArchiveDocument(
            id=uuid.uuid4(),
            family_id=family_id,
            title=payload.title,
            description=payload.description,
            document_type=payload.document_type,
            file_url=payload.file_url,
            uploaded_by=actor,
            associated_members=payload.associated_members,
            visibility=payload.visibility or "family_only",
            preservation_metadata=payload.preservation_metadata,
            tags=payload.tags,
            linked_stories=payload.linked_stories,
            linked_events=payload.linked_events,
            linked_recipes=payload.linked_recipes,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(doc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(doc)
        return doc

    async def update_document(self, document_id: uuid.UUID, payload: Any) -> ArchiveDocument:
        result = await self.db.execute(select(ArchiveDocument).where(ArchiveDocument.id == document_id))
        doc = result.scalars().first()
        if not doc:
            raise NotFoundException("Document not found")

        if payload.title is not None:
            doc.title = payload.title
        if payload.description is not None:
            doc.description = payload.description
        if payload.document_type is not None:
            doc.document_type = payload.document_type
        if payload.file_url is not None:
            doc.file_url = payload.file_url
        if payload.associated_members is not None:
            doc.associated_members = payload.associated_members
        if payload.visibility is not None:
            doc.visibility = payload.visibility
        if payload.preservation_metadata is not None:
            doc.preservation_metadata = payload.preservation_metadata
        if payload.tags is not None:
            doc.tags = payload.tags
        if payload.linked_stories is not None:
            doc.linked_stories = payload.linked_stories
        if payload.linked_events is not None:
            doc.linked_events = payload.linked_events
        if payload.linked_recipes is not None:
            doc.linked_recipes = payload.linked_recipes

        doc.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(doc)
        return doc

    async def delete_document(self, document_id: uuid.UUID) -> None:
        result = await self.db.execute(select(ArchiveDocument).where(ArchiveDocument.id == document_id))
        doc = result.scalars().first()
        if not doc:
            raise NotFoundException("Document not found")
        await self.db.delete(doc)
        await self.db.commit()

    async def search_documents(self, family_id: uuid.UUID, query: str) -> Sequence[ArchiveDocument]:
        q = query.lower()
        result = await self.db.execute(
            select(ArchiveDocument).where(ArchiveDocument.family_id == family_id).order_by(ArchiveDocument.created_at.desc())
        )
        docs = result.scalars().all()
        return [d for d in docs if q in (d.title or "").lower() or q in (d.description or "").lower()]


# ---- Albums ----

class FamilyAlbumService(HeritageBaseService):
    async def list_albums(self, family_id: uuid.UUID) -> Sequence[FamilyAlbum]:
        await self._get_family(family_id)
        result = await self.db.execute(
            select(FamilyAlbum).where(FamilyAlbum.family_id == family_id).order_by(FamilyAlbum.created_at.desc())
        )
        return result.scalars().all()

    async def get_album(self, album_id: uuid.UUID) -> FamilyAlbum:
        result = await self.db.execute(
            select(FamilyAlbum).where(FamilyAlbum.id == album_id)
        )
        album = result.scalars().first()
        if not album:
            raise NotFoundException("Album not found")
        return album

    async def create_album(self, family_id: uuid.UUID, payload: Any, actor: str) -> FamilyAlbum:
        await self._get_family(family_id)
        album = FamilyAlbum(
            id=uuid.uuid4(),
            family_id=family_id,
            name=payload.name,
            description=payload.description,
            album_type=payload.album_type,
            cover_photo_url=payload.cover_photo_url,
            year=payload.year,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(album)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(album)
        return album

    async def update_album(self, album_id: uuid.UUID, payload: Any) -> FamilyAlbum:
        result = await self.db.execute(select(FamilyAlbum).where(FamilyAlbum.id == album_id))
        album = result.scalars().first()
        if not album:
            raise NotFoundException("Album not found")

        if payload.name is not None:
            album.name = payload.name
        if payload.description is not None:
            album.description = payload.description
        if payload.album_type is not None:
            album.album_type = payload.album_type
        if payload.cover_photo_url is not None:
            album.cover_photo_url = payload.cover_photo_url
        if payload.year is not None:
            album.year = payload.year

        album.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(album)
        return album

    async def delete_album(self, album_id: uuid.UUID) -> None:
        result = await self.db.execute(select(FamilyAlbum).where(FamilyAlbum.id == album_id))
        album = result.scalars().first()
        if not album:
            raise NotFoundException("Album not found")
        await self.db.delete(album)
        await self.db.commit()

    async def add_item(self, album_id: uuid.UUID, payload: Any) -> AlbumItem:
        result = await self.db.execute(select(FamilyAlbum).where(FamilyAlbum.id == album_id))
        album = result.scalars().first()
        if not album:
            raise NotFoundException("Album not found")

        item = AlbumItem(
            id=uuid.uuid4(),
            album_id=album_id,
            item_type=payload.item_type,
            item_id=payload.item_id,
            file_url=payload.file_url,
            caption=payload.caption,
            sort_order=payload.sort_order or 0,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(item)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(item)
        return item

    async def remove_item(self, item_id: uuid.UUID) -> None:
        result = await self.db.execute(select(AlbumItem).where(AlbumItem.id == item_id))
        item = result.scalars().first()
        if not item:
            raise NotFoundException("Album item not found")
        await self.db.delete(item)
        await self.db.commit()
