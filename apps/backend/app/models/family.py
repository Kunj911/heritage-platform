import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Index,
    Uuid,
    JSON,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base


class Family(Base):
    __tablename__ = "families"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    origin_culture: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    primary_language: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    cuisine_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    family_crest_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_by: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_by_user = relationship("User", backref="created_families", foreign_keys=[created_by])
    members = relationship("FamilyMember", back_populates="family", cascade="all, delete-orphan")
    traditions = relationship("FamilyTradition", back_populates="family", cascade="all, delete-orphan")
    stories = relationship("FamilyStory", back_populates="family", cascade="all, delete-orphan")
    migrations = relationship("FamilyMigration", back_populates="family", cascade="all, delete-orphan")
    recipes = relationship("FamilyRecipe", back_populates="family", cascade="all, delete-orphan")
    occupations = relationship("FamilyOccupation", back_populates="family", cascade="all, delete-orphan")
    festivals = relationship("FamilyFestival", back_populates="family", cascade="all, delete-orphan")
    heirlooms = relationship("FamilyHeirloom", back_populates="family", cascade="all, delete-orphan")
    businesses = relationship("FamilyBusiness", back_populates="family", cascade="all, delete-orphan")
    events = relationship("FamilyEvent", back_populates="family", cascade="all, delete-orphan")
    documents = relationship("ArchiveDocument", back_populates="family", cascade="all, delete-orphan")
    albums = relationship("FamilyAlbum", back_populates="family", cascade="all, delete-orphan")
    timeline_events = relationship("TimelineEvent", back_populates="family", cascade="all, delete-orphan")
    milestones = relationship("FamilyMilestone", back_populates="family", cascade="all, delete-orphan")
    calendar_entries = relationship("CalendarEntry", back_populates="family", cascade="all, delete-orphan")
    branches = relationship("FamilyBranch", back_populates="family", cascade="all, delete-orphan")


class FamilyMember(Base):
    __tablename__ = "family_members"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    person_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("persons.id", ondelete="SET NULL"), nullable=True)

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    relationship_type: Mapped[str] = mapped_column(String(50), nullable=False)

    birth_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    death_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    biography: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    generation: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)

    # Governance fields
    verification_status: Mapped[str] = mapped_column(String(20), default="pending")
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="members")
    user = relationship("User", backref="family_memberships", foreign_keys=[user_id])
    person = relationship("Person", foreign_keys=[person_id])
    parent = relationship("FamilyMember", remote_side=[id], backref="children")

    __table_args__ = (
        Index("ix_family_members_family_id", "family_id"),
        Index("ix_family_members_verification_status", "verification_status"),
    )


class FamilyTradition(Base):
    __tablename__ = "family_traditions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    frequency: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    origin_story: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    media_urls: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    associated_members: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    family = relationship("Family", back_populates="traditions")

    __table_args__ = (
        Index("ix_family_traditions_family_category", "family_id", "category"),
    )


class FamilyStory(Base):
    __tablename__ = "family_stories"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    narrative: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    storyteller_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    story_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    era: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    location_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    cover_image: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    media_urls: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    media_attachments: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    visibility: Mapped[str] = mapped_column(String(20), default="family_only")
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    author_member_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)

    family = relationship("Family", back_populates="stories")
    storyteller = relationship("FamilyMember", foreign_keys=[storyteller_id])
    author = relationship("FamilyMember", foreign_keys=[author_member_id])

    __table_args__ = (
        Index("ix_family_stories_type_featured", "family_id", "story_type", "is_featured"),
    )


class FamilyMigration(Base):
    __tablename__ = "family_migrations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    migration_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    person_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("persons.id", ondelete="SET NULL"), nullable=True)
    from_location: Mapped[str] = mapped_column(String(255), nullable=False)
    to_location: Mapped[str] = mapped_column(String(255), nullable=False)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    migration_date: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    story: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    photos: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    documents: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="migrations")

    __table_args__ = (
        Index("ix_family_migrations_family_id", "family_id"),
    )


class FamilyRecipe(Base):
    __tablename__ = "family_recipes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ingredients: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cooking_time: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    serving_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    origin_region: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_by_member_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    visibility: Mapped[str] = mapped_column(String(50), default="family_only")
    cover_image: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    recipe_video: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    generation_source: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    family_branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_branches.id", ondelete="SET NULL"), nullable=True)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="recipes")


class FamilyOccupation(Base):
    __tablename__ = "family_occupations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    occupation_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    generation_practiced: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="occupations")


class FamilyFestival(Base):
    __tablename__ = "family_festivals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    festival_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    family_significance: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    preparation_steps: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    rituals: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    associated_recipes: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    associated_stories: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    photos: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    videos: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="festivals")


class FamilyHeirloom(Base):
    __tablename__ = "family_heirlooms"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    current_owner: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    historical_owner: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    origin_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    media: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    story: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="heirlooms")


class FamilyBusiness(Base):
    __tablename__ = "family_businesses"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    business_name: Mapped[str] = mapped_column(String(255), nullable=False)
    founder: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    founded_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    history: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timeline: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    photos: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    documents: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    achievements: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="businesses")


class FamilyEvent(Base):
    __tablename__ = "family_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    event_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    associated_members: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    photos: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Sprint 6 extended fields
    start_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    end_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    organizer_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    visibility: Mapped[str] = mapped_column(String(20), default="family_only")
    cover_image: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="planned")
    associated_branches: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    is_reunion: Mapped[bool] = mapped_column(Boolean, default=False)
    is_highlighted: Mapped[bool] = mapped_column(Boolean, default=False)
    schedule: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    budget_total: Mapped[Optional[float]] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="events")
    organizer = relationship("FamilyMember", foreign_keys=[organizer_id])
    guests = relationship("EventGuest", back_populates="event", cascade="all, delete-orphan")
    discussions = relationship("EventDiscussion", back_populates="event", cascade="all, delete-orphan")
    tasks = relationship("EventTask", back_populates="event", cascade="all, delete-orphan")
    budget_items = relationship("EventBudgetItem", back_populates="event", cascade="all, delete-orphan")
    media_items = relationship("EventMedia", back_populates="event", cascade="all, delete-orphan")
    announcements = relationship("EventAnnouncement", back_populates="event", cascade="all, delete-orphan")
    branch_participations = relationship("BranchParticipation", back_populates="event", cascade="all, delete-orphan")
    archives = relationship("EventArchive", back_populates="event", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_family_events_type_year", "family_id", "event_type", "event_year"),
        Index("ix_family_events_status", "family_id", "status"),
    )


class EventGuest(Base):
    __tablename__ = "event_guests"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    member_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False)
    rsvp_status: Mapped[str] = mapped_column(String(20), default="pending")
    invited_via: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    invited_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    responded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="guests")
    member = relationship("FamilyMember", foreign_keys=[member_id])

    __table_args__ = (
        Index("ix_event_guests_event", "event_id"),
        Index("ix_event_guests_member", "member_id"),
        Index("ix_event_guests_rsvp", "event_id", "rsvp_status"),
    )


class EventDiscussion(Base):
    __tablename__ = "event_discussions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    author_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("event_discussions.id", ondelete="CASCADE"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="discussions")
    author = relationship("FamilyMember", foreign_keys=[author_id])
    replies = relationship("EventDiscussion", backref="thread_parent", remote_side=[id], cascade="all")

    __table_args__ = (
        Index("ix_event_discussions_event", "event_id"),
    )


class EventTask(Base):
    __tablename__ = "event_tasks"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assignee_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    due_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="tasks")
    assignee = relationship("FamilyMember", foreign_keys=[assignee_id])

    __table_args__ = (
        Index("ix_event_tasks_event", "event_id"),
        Index("ix_event_tasks_assignee", "assignee_id"),
    )


class EventBudgetItem(Base):
    __tablename__ = "event_budget_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    amount: Mapped[float] = mapped_column(nullable=False)
    paid_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="budget_items")

    __table_args__ = (
        Index("ix_event_budget_event", "event_id"),
    )


class EventMedia(Base):
    __tablename__ = "event_media"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    media_type: Mapped[str] = mapped_column(String(20), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uploaded_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="media_items")

    __table_args__ = (
        Index("ix_event_media_event", "event_id"),
        Index("ix_event_media_type", "event_id", "media_type"),
    )


class EventAnnouncement(Base):
    __tablename__ = "event_announcements"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="announcements")

    __table_args__ = (
        Index("ix_event_announcements_event", "event_id"),
    )


class BranchParticipation(Base):
    __tablename__ = "branch_participations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    branch_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False)
    attendance_count: Mapped[int] = mapped_column(Integer, default=0)
    participation_pct: Mapped[Optional[float]] = mapped_column(nullable=True)
    contribution_pct: Mapped[Optional[float]] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="branch_participations")
    branch = relationship("FamilyBranch", foreign_keys=[branch_id])

    __table_args__ = (
        Index("ix_branch_participation_event", "event_id"),
        Index("ix_branch_participation_branch", "branch_id"),
    )


class EventArchive(Base):
    __tablename__ = "event_archives"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=False)
    archive_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    is_permanent: Mapped[bool] = mapped_column(Boolean, default=False)

    archived_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    event = relationship("FamilyEvent", back_populates="archives")


class CalendarEntry(Base):
    __tablename__ = "calendar_entries"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    event_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_events.id", ondelete="CASCADE"), nullable=True)
    entry_type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    event_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    event_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    linked_member_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    auto_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    recurrence: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="calendar_entries")
    event = relationship("FamilyEvent", foreign_keys=[event_id])
    linked_member = relationship("FamilyMember", foreign_keys=[linked_member_id])

    __table_args__ = (
        Index("ix_calendar_family_date", "family_id", "event_date"),
        Index("ix_calendar_entry_type", "family_id", "entry_type"),
    )


class ArchiveDocument(Base):
    __tablename__ = "archive_documents"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    document_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    uploaded_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    associated_members: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    visibility: Mapped[str] = mapped_column(String(20), default="family_only")
    preservation_metadata: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    tags: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_stories: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_events: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_recipes: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="documents")

    __table_args__ = (
        Index("ix_archive_documents_type", "family_id", "document_type"),
    )


class FamilyAlbum(Base):
    __tablename__ = "family_albums"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    album_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    cover_photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="albums")
    items = relationship("AlbumItem", back_populates="album", cascade="all, delete-orphan", lazy="selectin")


class AlbumItem(Base):
    __tablename__ = "album_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    album_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("family_albums.id", ondelete="CASCADE"), nullable=False)
    item_type: Mapped[str] = mapped_column(String(20), nullable=False)
    item_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True)
    file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    album = relationship("FamilyAlbum", back_populates="items")


class TimelineEvent(Base):
    __tablename__ = "timeline_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    event_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    event_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    is_highlighted: Mapped[bool] = mapped_column(Boolean, default=False)

    latitude: Mapped[Optional[float]] = mapped_column(nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(nullable=True)
    location_metadata: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    linked_members: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_stories: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_recipes: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_documents: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_traditions: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_businesses: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_heirlooms: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_events: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    linked_media: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="timeline_events")

    __table_args__ = (
        Index("ix_timeline_family_year", "family_id", "event_year"),
        Index("ix_timeline_event_type_year", "family_id", "event_type", "event_year"),
    )


class FamilyMilestone(Base):
    __tablename__ = "family_milestones"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    milestone_type: Mapped[str] = mapped_column(String(50), nullable=False)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_highlighted: Mapped[bool] = mapped_column(Boolean, default=False)
    linked_event_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("timeline_events.id", ondelete="SET NULL"), nullable=True)
    linked_members: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    family = relationship("Family", back_populates="milestones")
    linked_event = relationship("TimelineEvent", foreign_keys=[linked_event_id])
