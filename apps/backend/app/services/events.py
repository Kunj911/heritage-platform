import uuid
from datetime import datetime, timezone
from typing import Optional, Any, Sequence

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import (
    Family,
    FamilyMember,
    FamilyEvent,
    EventGuest,
    EventDiscussion,
    EventTask,
    EventBudgetItem,
    EventMedia,
    EventAnnouncement,
    BranchParticipation,
    EventArchive,
    CalendarEntry,
)
from app.models.family_branch import FamilyBranch
from app.core.exceptions import NotFoundException


class EventsBaseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_family(self, family_id: uuid.UUID) -> Family:
        from app.repositories.family import FamilyRepository
        repo = FamilyRepository(self.db)
        family = await repo.get_by_id(family_id)
        if not family:
            raise NotFoundException("Family not found")
        return family

    async def _get_member_name(self, member_id: Optional[uuid.UUID]) -> Optional[str]:
        if not member_id:
            return None
        result = await self.db.execute(select(FamilyMember).where(FamilyMember.id == member_id))
        m = result.scalars().first()
        if m:
            return f"{m.first_name} {m.last_name or ''}".strip()
        return None

    async def _get_branch_name(self, branch_id: uuid.UUID) -> Optional[str]:
        result = await self.db.execute(select(FamilyBranch).where(FamilyBranch.id == branch_id))
        b = result.scalars().first()
        return b.branch_name if b else None


# ---- Events CRUD ----

class EventsService(EventsBaseService):
    async def list_events(self, family_id: uuid.UUID, status: Optional[str] = None,
                          event_type: Optional[str] = None) -> Sequence[FamilyEvent]:
        await self._get_family(family_id)
        stmt = select(FamilyEvent).where(FamilyEvent.family_id == family_id)
        if status:
            stmt = stmt.where(FamilyEvent.status == status)
        if event_type:
            stmt = stmt.where(FamilyEvent.event_type == event_type)
        stmt = stmt.order_by(FamilyEvent.event_year.desc().nullslast(), FamilyEvent.created_at.desc())
        result = await self.db.execute(stmt)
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
            start_date=payload.start_date,
            end_date=payload.end_date,
            location=payload.location,
            organizer_id=payload.organizer_id,
            visibility=payload.visibility or "family_only",
            cover_image=payload.cover_image,
            status=payload.status or "planned",
            associated_members=payload.associated_members,
            associated_branches=payload.associated_branches,
            is_reunion=payload.is_reunion or False,
            is_highlighted=payload.is_highlighted or False,
            schedule=payload.schedule,
            budget_total=payload.budget_total,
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

        for field in ["title", "event_type", "description", "event_date", "event_year",
                       "start_date", "end_date", "location", "organizer_id", "visibility",
                       "cover_image", "status", "associated_members", "associated_branches",
                       "is_reunion", "is_highlighted", "schedule", "budget_total"]:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(event, field, val)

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

    async def get_event_center(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        all_events = await self.list_events(family_id)
        upcoming, ongoing, past, reunions = [], [], [], []
        now = datetime.now(timezone.utc)
        for e in all_events:
            if e.is_reunion:
                reunions.append(e)
            if e.status == "ongoing":
                ongoing.append(e)
            elif e.status == "planned":
                upcoming.append(e)
            elif e.status in ("completed", "cancelled"):
                past.append(e)
        return {
            "upcoming": upcoming,
            "ongoing": ongoing,
            "past": past,
            "reunions": reunions,
            "total": len(all_events),
        }

    async def get_events_by_type(self, family_id: uuid.UUID, event_type: str) -> Sequence[FamilyEvent]:
        return await self.list_events(family_id, event_type=event_type)

    async def search_events(self, family_id: uuid.UUID, query: str) -> Sequence[FamilyEvent]:
        q = query.lower()
        result = await self.db.execute(
            select(FamilyEvent).where(FamilyEvent.family_id == family_id)
        )
        events = result.scalars().all()
        return [e for e in events if
                q in (e.title or "").lower() or
                q in (e.description or "").lower() or
                q in (e.location or "").lower()]


# ---- Event Guests / RSVP ----

class EventGuestService(EventsBaseService):
    async def list_guests(self, event_id: uuid.UUID, rsvp_status: Optional[str] = None) -> Sequence[EventGuest]:
        stmt = select(EventGuest).where(EventGuest.event_id == event_id)
        if rsvp_status:
            stmt = stmt.where(EventGuest.rsvp_status == rsvp_status)
        stmt = stmt.order_by(EventGuest.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def add_guest(self, event_id: uuid.UUID, payload: Any, actor: str) -> EventGuest:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")

        guest = EventGuest(
            id=uuid.uuid4(),
            event_id=event_id,
            member_id=payload.member_id,
            rsvp_status=payload.rsvp_status or "pending",
            invited_via=payload.invited_via,
            invited_by=actor,
            notes=payload.notes,
            created_at=datetime.now(timezone.utc),
        )
        if guest.rsvp_status != "pending":
            guest.responded_at = datetime.now(timezone.utc)
        self.db.add(guest)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(guest)
        return guest

    async def update_guest(self, guest_id: uuid.UUID, payload: Any) -> EventGuest:
        result = await self.db.execute(select(EventGuest).where(EventGuest.id == guest_id))
        guest = result.scalars().first()
        if not guest:
            raise NotFoundException("Guest not found")
        if payload.rsvp_status is not None:
            guest.rsvp_status = payload.rsvp_status
            guest.responded_at = datetime.now(timezone.utc)
        if payload.notes is not None:
            guest.notes = payload.notes
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(guest)
        return guest

    async def remove_guest(self, guest_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventGuest).where(EventGuest.id == guest_id))
        guest = result.scalars().first()
        if not guest:
            raise NotFoundException("Guest not found")
        await self.db.delete(guest)
        await self.db.commit()

    async def get_rsvp_summary(self, event_id: uuid.UUID) -> dict:
        total = await self.db.execute(
            select(func.count()).where(EventGuest.event_id == event_id)
        )
        total_count = total.scalar() or 0
        statuses = {}
        for s in ["going", "maybe", "not_going", "pending"]:
            c = await self.db.execute(
                select(func.count()).where(
                    EventGuest.event_id == event_id,
                    EventGuest.rsvp_status == s,
                )
            )
            statuses[s] = c.scalar() or 0
        return {"total": total_count, **statuses}

    async def bulk_invite(self, event_id: uuid.UUID, member_ids: list[uuid.UUID],
                          invited_via: str, actor: str) -> list[EventGuest]:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        guests = []
        for mid in member_ids:
            existing = await self.db.execute(
                select(EventGuest).where(
                    EventGuest.event_id == event_id,
                    EventGuest.member_id == mid,
                )
            )
            if existing.scalars().first():
                continue
            guest = EventGuest(
                id=uuid.uuid4(),
                event_id=event_id,
                member_id=mid,
                rsvp_status="pending",
                invited_via=invited_via,
                invited_by=actor,
                created_at=datetime.now(timezone.utc),
            )
            self.db.add(guest)
            guests.append(guest)
        await self.db.flush()
        await self.db.commit()
        for g in guests:
            await self.db.refresh(g)
        return guests


# ---- Event Discussions ----

class EventDiscussionService(EventsBaseService):
    async def list_discussions(self, event_id: uuid.UUID) -> Sequence[EventDiscussion]:
        result = await self.db.execute(
            select(EventDiscussion).where(
                EventDiscussion.event_id == event_id,
                EventDiscussion.parent_id.is_(None),
            ).order_by(EventDiscussion.created_at.asc())
        )
        return result.scalars().all()

    async def create_discussion(self, event_id: uuid.UUID, payload: Any, actor: str) -> EventDiscussion:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        disc = EventDiscussion(
            id=uuid.uuid4(),
            event_id=event_id,
            author_id=payload.author_id if hasattr(payload, 'author_id') and payload.author_id else None,
            content=payload.content,
            parent_id=payload.parent_id,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(disc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(disc)
        return disc

    async def delete_discussion(self, discussion_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventDiscussion).where(EventDiscussion.id == discussion_id))
        disc = result.scalars().first()
        if not disc:
            raise NotFoundException("Discussion not found")
        await self.db.delete(disc)
        await self.db.commit()


# ---- Event Tasks ----

class EventTaskService(EventsBaseService):
    async def list_tasks(self, event_id: uuid.UUID, status: Optional[str] = None) -> Sequence[EventTask]:
        stmt = select(EventTask).where(EventTask.event_id == event_id)
        if status:
            stmt = stmt.where(EventTask.status == status)
        stmt = stmt.order_by(EventTask.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_task(self, event_id: uuid.UUID, payload: Any, actor: str) -> EventTask:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        task = EventTask(
            id=uuid.uuid4(),
            event_id=event_id,
            title=payload.title,
            description=payload.description,
            assignee_id=payload.assignee_id,
            status=payload.status or "pending",
            due_date=payload.due_date,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        self.db.add(task)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def update_task(self, task_id: uuid.UUID, payload: Any) -> EventTask:
        result = await self.db.execute(select(EventTask).where(EventTask.id == task_id))
        task = result.scalars().first()
        if not task:
            raise NotFoundException("Task not found")
        for field in ["title", "description", "assignee_id", "status", "due_date"]:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(task, field, val)
        task.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete_task(self, task_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventTask).where(EventTask.id == task_id))
        task = result.scalars().first()
        if not task:
            raise NotFoundException("Task not found")
        await self.db.delete(task)
        await self.db.commit()


# ---- Event Budget ----

class EventBudgetService(EventsBaseService):
    async def list_budget_items(self, event_id: uuid.UUID) -> Sequence[EventBudgetItem]:
        result = await self.db.execute(
            select(EventBudgetItem).where(EventBudgetItem.event_id == event_id).order_by(EventBudgetItem.created_at)
        )
        return result.scalars().all()

    async def add_budget_item(self, event_id: uuid.UUID, payload: Any) -> EventBudgetItem:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        item = EventBudgetItem(
            id=uuid.uuid4(),
            event_id=event_id,
            category=payload.category,
            description=payload.description,
            amount=payload.amount,
            paid_by=payload.paid_by,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(item)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(item)
        return item

    async def update_budget_item(self, item_id: uuid.UUID, payload: Any) -> EventBudgetItem:
        result = await self.db.execute(select(EventBudgetItem).where(EventBudgetItem.id == item_id))
        item = result.scalars().first()
        if not item:
            raise NotFoundException("Budget item not found")
        for field in ["category", "description", "amount", "paid_by"]:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(item, field, val)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(item)
        return item

    async def delete_budget_item(self, item_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventBudgetItem).where(EventBudgetItem.id == item_id))
        item = result.scalars().first()
        if not item:
            raise NotFoundException("Budget item not found")
        await self.db.delete(item)
        await self.db.commit()

    async def get_budget_summary(self, event_id: uuid.UUID) -> dict:
        items = await self.list_budget_items(event_id)
        total = sum(i.amount for i in items)
        by_category = {}
        for i in items:
            by_category[i.category] = by_category.get(i.category, 0) + i.amount
        return {"total": total, "by_category": by_category, "count": len(items)}


# ---- Event Media ----

class EventMediaService(EventsBaseService):
    async def list_media(self, event_id: uuid.UUID, media_type: Optional[str] = None) -> Sequence[EventMedia]:
        stmt = select(EventMedia).where(EventMedia.event_id == event_id)
        if media_type:
            stmt = stmt.where(EventMedia.media_type == media_type)
        stmt = stmt.order_by(EventMedia.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def add_media(self, event_id: uuid.UUID, payload: Any, actor: str) -> EventMedia:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        media = EventMedia(
            id=uuid.uuid4(),
            event_id=event_id,
            media_type=payload.media_type,
            file_url=payload.file_url,
            caption=payload.caption,
            uploaded_by=actor,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(media)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(media)
        return media

    async def delete_media(self, media_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventMedia).where(EventMedia.id == media_id))
        media = result.scalars().first()
        if not media:
            raise NotFoundException("Media not found")
        await self.db.delete(media)
        await self.db.commit()

    async def get_gallery_summary(self, event_id: uuid.UUID) -> dict:
        photos = await self.list_media(event_id, media_type="photo")
        videos = await self.list_media(event_id, media_type="video")
        docs = await self.list_media(event_id, media_type="document")
        return {
            "photos": len(photos),
            "videos": len(videos),
            "documents": len(docs),
            "total": len(photos) + len(videos) + len(docs),
        }


# ---- Event Announcements ----

class EventAnnouncementService(EventsBaseService):
    async def list_announcements(self, event_id: uuid.UUID) -> Sequence[EventAnnouncement]:
        result = await self.db.execute(
            select(EventAnnouncement).where(EventAnnouncement.event_id == event_id).order_by(EventAnnouncement.created_at.desc())
        )
        return result.scalars().all()

    async def create_announcement(self, event_id: uuid.UUID, payload: Any, actor: str) -> EventAnnouncement:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        ann = EventAnnouncement(
            id=uuid.uuid4(),
            event_id=event_id,
            title=payload.title,
            content=payload.content,
            created_by=actor,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(ann)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(ann)
        return ann

    async def delete_announcement(self, announcement_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventAnnouncement).where(EventAnnouncement.id == announcement_id))
        ann = result.scalars().first()
        if not ann:
            raise NotFoundException("Announcement not found")
        await self.db.delete(ann)
        await self.db.commit()


# ---- Branch Participation ----

class BranchParticipationService(EventsBaseService):
    async def list_participations(self, event_id: uuid.UUID) -> Sequence[BranchParticipation]:
        result = await self.db.execute(
            select(BranchParticipation).where(BranchParticipation.event_id == event_id)
        )
        return result.scalars().all()

    async def add_participation(self, event_id: uuid.UUID, payload: Any) -> BranchParticipation:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        if not ev.scalars().first():
            raise NotFoundException("Event not found")
        bp = BranchParticipation(
            id=uuid.uuid4(),
            event_id=event_id,
            branch_id=payload.branch_id,
            attendance_count=payload.attendance_count or 0,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(bp)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(bp)
        return bp

    async def update_participation(self, participation_id: uuid.UUID, payload: Any) -> BranchParticipation:
        result = await self.db.execute(select(BranchParticipation).where(BranchParticipation.id == participation_id))
        bp = result.scalars().first()
        if not bp:
            raise NotFoundException("Participation not found")
        for field in ["attendance_count", "participation_pct", "contribution_pct"]:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(bp, field, val)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(bp)
        return bp

    async def remove_participation(self, participation_id: uuid.UUID) -> None:
        result = await self.db.execute(select(BranchParticipation).where(BranchParticipation.id == participation_id))
        bp = result.scalars().first()
        if not bp:
            raise NotFoundException("Participation not found")
        await self.db.delete(bp)
        await self.db.commit()


# ---- Event Archive ----

class EventArchiveService(EventsBaseService):
    async def get_archive(self, event_id: uuid.UUID) -> Optional[EventArchive]:
        result = await self.db.execute(
            select(EventArchive).where(EventArchive.event_id == event_id)
        )
        return result.scalars().first()

    async def create_archive(self, event_id: uuid.UUID, payload: Any) -> EventArchive:
        ev = await self.db.execute(select(FamilyEvent).where(FamilyEvent.id == event_id))
        event = ev.scalars().first()
        if not event:
            raise NotFoundException("Event not found")

        existing = await self.get_archive(event_id)
        if existing:
            raise ValueError("Archive already exists for this event")

        archive = EventArchive(
            id=uuid.uuid4(),
            event_id=event_id,
            is_permanent=payload.is_permanent or False,
            archive_metadata=payload.archive_metadata,
            archived_at=datetime.now(timezone.utc),
        )
        event.status = "completed"
        self.db.add(archive)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(archive)
        return archive

    async def delete_archive(self, archive_id: uuid.UUID) -> None:
        result = await self.db.execute(select(EventArchive).where(EventArchive.id == archive_id))
        archive = result.scalars().first()
        if not archive:
            raise NotFoundException("Archive not found")
        await self.db.delete(archive)
        await self.db.commit()


# ---- Calendar ----

class CalendarService(EventsBaseService):
    async def list_entries(self, family_id: uuid.UUID, entry_type: Optional[str] = None,
                           year: Optional[int] = None, month: Optional[str] = None) -> Sequence[CalendarEntry]:
        await self._get_family(family_id)
        stmt = select(CalendarEntry).where(CalendarEntry.family_id == family_id)
        if entry_type:
            stmt = stmt.where(CalendarEntry.entry_type == entry_type)
        if year:
            stmt = stmt.where(CalendarEntry.event_year == year)
        stmt = stmt.order_by(CalendarEntry.event_date, CalendarEntry.event_year)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_entry(self, family_id: uuid.UUID, payload: Any) -> CalendarEntry:
        await self._get_family(family_id)
        entry = CalendarEntry(
            id=uuid.uuid4(),
            family_id=family_id,
            event_id=payload.event_id if hasattr(payload, 'event_id') else None,
            entry_type=payload.entry_type,
            title=payload.title,
            event_date=payload.event_date,
            event_year=payload.event_year,
            linked_member_id=payload.linked_member_id,
            auto_generated=payload.auto_generated or False,
            recurrence=payload.recurrence,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(entry)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def update_entry(self, entry_id: uuid.UUID, payload: Any) -> CalendarEntry:
        result = await self.db.execute(select(CalendarEntry).where(CalendarEntry.id == entry_id))
        entry = result.scalars().first()
        if not entry:
            raise NotFoundException("Calendar entry not found")
        for field in ["title", "event_date", "event_year", "recurrence"]:
            val = getattr(payload, field, None)
            if val is not None:
                setattr(entry, field, val)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def delete_entry(self, entry_id: uuid.UUID) -> None:
        result = await self.db.execute(select(CalendarEntry).where(CalendarEntry.id == entry_id))
        entry = result.scalars().first()
        if not entry:
            raise NotFoundException("Calendar entry not found")
        await self.db.delete(entry)
        await self.db.commit()


# ---- Birthday & Anniversary Engine ----

class BirthdayAnniversaryEngine(EventsBaseService):
    async def generate(self, family_id: uuid.UUID) -> dict:
        await self._get_family(family_id)
        members = await self.db.execute(
            select(FamilyMember).where(FamilyMember.family_id == family_id)
        )
        members = members.scalars().all()
        generated = 0
        entries = []

        for member in members:
            full_name = f"{member.first_name} {member.last_name or ''}".strip()

            if member.birth_year:
                existing = await self.db.execute(
                    select(CalendarEntry).where(
                        CalendarEntry.family_id == family_id,
                        CalendarEntry.entry_type == "birthday",
                        CalendarEntry.linked_member_id == member.id,
                        CalendarEntry.auto_generated == True,
                    )
                )
                if not existing.scalars().first():
                    entry = CalendarEntry(
                        id=uuid.uuid4(),
                        family_id=family_id,
                        entry_type="birthday",
                        title=f"{full_name} Birthday",
                        event_date=f"{member.birth_year}",
                        event_year=member.birth_year,
                        linked_member_id=member.id,
                        auto_generated=True,
                        recurrence="yearly",
                        created_at=datetime.now(timezone.utc),
                    )
                    self.db.add(entry)
                    entries.append(entry)
                    generated += 1

        await self.db.flush()
        await self.db.commit()
        return {"generated": generated, "entries": entries}
