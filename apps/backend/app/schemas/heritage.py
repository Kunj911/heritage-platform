from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


# ---- Extended FamilyStory ----

class FamilyStoryCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    narrative: Optional[str] = None
    storyteller_id: Optional[UUID] = None
    story_type: Optional[str] = None
    era: Optional[str] = None
    location_id: Optional[UUID] = None
    cover_image: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    media_attachments: Optional[list] = None
    visibility: str = "family_only"
    is_featured: bool = False
    author_member_id: Optional[UUID] = None


class FamilyStoryUpdate(BaseModel):
    title: Optional[str] = None
    narrative: Optional[str] = None
    storyteller_id: Optional[UUID] = None
    story_type: Optional[str] = None
    era: Optional[str] = None
    location_id: Optional[UUID] = None
    cover_image: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    media_attachments: Optional[list] = None
    visibility: Optional[str] = None
    is_featured: Optional[bool] = None
    author_member_id: Optional[UUID] = None


class FamilyStoryResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    narrative: Optional[str] = None
    storyteller_id: Optional[UUID] = None
    story_type: Optional[str] = None
    era: Optional[str] = None
    location_id: Optional[UUID] = None
    cover_image: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    media_attachments: Optional[list] = None
    visibility: str = "family_only"
    is_featured: bool = False
    author_member_id: Optional[UUID] = None
    created_by: Optional[str] = None
    created_by_relationship: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Extended FamilyTradition ----

class FamilyTraditionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    title: Optional[str] = None
    category: str = Field(..., max_length=50)
    description: Optional[str] = None
    frequency: Optional[str] = None
    origin_story: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    associated_members: Optional[list] = None


class FamilyTraditionUpdate(BaseModel):
    name: Optional[str] = None
    title: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    frequency: Optional[str] = None
    origin_story: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    associated_members: Optional[list] = None


class FamilyTraditionResponse(BaseModel):
    id: UUID
    family_id: UUID
    name: str
    title: Optional[str] = None
    category: str
    description: Optional[str] = None
    frequency: Optional[str] = None
    origin_story: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    associated_members: Optional[list] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- FamilyFestival ----

class FamilyFestivalCreate(BaseModel):
    festival_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    family_significance: Optional[str] = None
    preparation_steps: Optional[list] = None
    rituals: Optional[list] = None
    associated_recipes: Optional[list] = None
    associated_stories: Optional[list] = None
    photos: Optional[list] = None
    videos: Optional[list] = None


class FamilyFestivalUpdate(BaseModel):
    festival_name: Optional[str] = None
    description: Optional[str] = None
    family_significance: Optional[str] = None
    preparation_steps: Optional[list] = None
    rituals: Optional[list] = None
    associated_recipes: Optional[list] = None
    associated_stories: Optional[list] = None
    photos: Optional[list] = None
    videos: Optional[list] = None


class FamilyFestivalResponse(BaseModel):
    id: UUID
    family_id: UUID
    festival_name: str
    description: Optional[str] = None
    family_significance: Optional[str] = None
    preparation_steps: Optional[list] = None
    rituals: Optional[list] = None
    associated_recipes: Optional[list] = None
    associated_stories: Optional[list] = None
    photos: Optional[list] = None
    videos: Optional[list] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- FamilyHeirloom ----

class FamilyHeirloomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    current_owner: Optional[str] = None
    historical_owner: Optional[str] = None
    origin_date: Optional[str] = None
    media: Optional[list] = None
    location: Optional[str] = None
    story: Optional[str] = None


class FamilyHeirloomUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    current_owner: Optional[str] = None
    historical_owner: Optional[str] = None
    origin_date: Optional[str] = None
    media: Optional[list] = None
    location: Optional[str] = None
    story: Optional[str] = None


class FamilyHeirloomResponse(BaseModel):
    id: UUID
    family_id: UUID
    name: str
    description: Optional[str] = None
    current_owner: Optional[str] = None
    historical_owner: Optional[str] = None
    origin_date: Optional[str] = None
    media: Optional[list] = None
    location: Optional[str] = None
    story: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- FamilyBusiness ----

class FamilyBusinessCreate(BaseModel):
    business_name: str = Field(..., min_length=1, max_length=255)
    founder: Optional[str] = None
    founded_date: Optional[str] = None
    industry: Optional[str] = None
    history: Optional[str] = None
    timeline: Optional[list] = None
    photos: Optional[list] = None
    documents: Optional[list] = None
    achievements: Optional[list] = None


class FamilyBusinessUpdate(BaseModel):
    business_name: Optional[str] = None
    founder: Optional[str] = None
    founded_date: Optional[str] = None
    industry: Optional[str] = None
    history: Optional[str] = None
    timeline: Optional[list] = None
    photos: Optional[list] = None
    documents: Optional[list] = None
    achievements: Optional[list] = None


class FamilyBusinessResponse(BaseModel):
    id: UUID
    family_id: UUID
    business_name: str
    founder: Optional[str] = None
    founded_date: Optional[str] = None
    industry: Optional[str] = None
    history: Optional[str] = None
    timeline: Optional[list] = None
    photos: Optional[list] = None
    documents: Optional[list] = None
    achievements: Optional[list] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- FamilyEvent (Timeline) ----

class FamilyEventCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    event_type: str = Field(..., max_length=50)
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    associated_members: Optional[list] = None
    photos: Optional[list] = None


class FamilyEventUpdate(BaseModel):
    title: Optional[str] = None
    event_type: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    associated_members: Optional[list] = None
    photos: Optional[list] = None


class FamilyEventResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    event_type: str
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    associated_members: Optional[list] = None
    photos: Optional[list] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Heritage Dashboard ----

class HeritageDashboardResponse(BaseModel):
    total_stories: int = 0
    total_traditions: int = 0
    total_festivals: int = 0
    total_heirlooms: int = 0
    total_businesses: int = 0
    total_events: int = 0
    total_recipes: int = 0
    total_migrations: int = 0
    total_members: int = 0
    featured_stories: list[FamilyStoryResponse] = []
    recent_stories: list[FamilyStoryResponse] = []
    upcoming_events: list[FamilyEventResponse] = []


class MemberContributionsResponse(BaseModel):
    member_id: UUID
    full_name: str
    stories_count: int = 0
    recipes_count: int = 0
    traditions_count: int = 0
    migrations_count: int = 0


class HeritageTimelineResponse(BaseModel):
    events: list[FamilyEventResponse]


# ---- ArchiveDocument ----

class ArchiveDocumentCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    document_type: str = Field(..., max_length=50)
    file_url: Optional[str] = None
    uploaded_by: Optional[str] = None
    associated_members: Optional[list] = None
    visibility: str = "family_only"
    preservation_metadata: Optional[dict] = None
    tags: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_events: Optional[list] = None
    linked_recipes: Optional[list] = None


class ArchiveDocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    document_type: Optional[str] = None
    file_url: Optional[str] = None
    uploaded_by: Optional[str] = None
    associated_members: Optional[list] = None
    visibility: Optional[str] = None
    preservation_metadata: Optional[dict] = None
    tags: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_events: Optional[list] = None
    linked_recipes: Optional[list] = None


class ArchiveDocumentResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    description: Optional[str] = None
    document_type: str
    file_url: Optional[str] = None
    uploaded_by: Optional[str] = None
    associated_members: Optional[list] = None
    visibility: str = "family_only"
    preservation_metadata: Optional[dict] = None
    tags: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_events: Optional[list] = None
    linked_recipes: Optional[list] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- FamilyAlbum ----

class FamilyAlbumCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    album_type: Optional[str] = None
    cover_photo_url: Optional[str] = None
    year: Optional[int] = None


class FamilyAlbumUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    album_type: Optional[str] = None
    cover_photo_url: Optional[str] = None
    year: Optional[int] = None


class AlbumItemCreate(BaseModel):
    item_type: str = Field(..., max_length=20)
    item_id: Optional[UUID] = None
    file_url: Optional[str] = None
    caption: Optional[str] = None
    sort_order: int = 0


class AlbumItemResponse(BaseModel):
    id: UUID
    album_id: UUID
    item_type: str
    item_id: Optional[UUID] = None
    file_url: Optional[str] = None
    caption: Optional[str] = None
    sort_order: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class FamilyAlbumResponse(BaseModel):
    id: UUID
    family_id: UUID
    name: str
    description: Optional[str] = None
    album_type: Optional[str] = None
    cover_photo_url: Optional[str] = None
    created_by: Optional[str] = None
    year: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    items: list[AlbumItemResponse] = []

    class Config:
        from_attributes = True


# ---- Timeline Events ----

EVENT_TYPES = [
    "birth", "marriage", "death", "migration", "education", "business",
    "property", "story", "recipe", "tradition", "festival", "achievement",
    "award", "military_service", "political_service", "family_event",
    "graduation", "retirement", "reunion", "purchase", "construction",
    "milestone", "custom",
]


class TimelineEventCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_type: str = Field(..., max_length=50)
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    is_highlighted: bool = False
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_metadata: Optional[dict] = None
    linked_members: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_recipes: Optional[list] = None
    linked_documents: Optional[list] = None
    linked_traditions: Optional[list] = None
    linked_businesses: Optional[list] = None
    linked_heirlooms: Optional[list] = None
    linked_events: Optional[list] = None
    linked_media: Optional[list] = None


class TimelineEventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    is_highlighted: Optional[bool] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_metadata: Optional[dict] = None
    linked_members: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_recipes: Optional[list] = None
    linked_documents: Optional[list] = None
    linked_traditions: Optional[list] = None
    linked_businesses: Optional[list] = None
    linked_heirlooms: Optional[list] = None
    linked_events: Optional[list] = None
    linked_media: Optional[list] = None


class TimelineEventResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    description: Optional[str] = None
    event_type: str
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    is_highlighted: bool = False
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_metadata: Optional[dict] = None
    linked_members: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_recipes: Optional[list] = None
    linked_documents: Optional[list] = None
    linked_traditions: Optional[list] = None
    linked_businesses: Optional[list] = None
    linked_heirlooms: Optional[list] = None
    linked_events: Optional[list] = None
    linked_media: Optional[list] = None
    created_by: Optional[str] = None
    created_by_relationship: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Family Milestones ----

class FamilyMilestoneCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    milestone_type: str = Field(..., max_length=50)
    year: Optional[int] = None
    is_highlighted: bool = False
    linked_event_id: Optional[UUID] = None
    linked_members: Optional[list] = None


class FamilyMilestoneUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    milestone_type: Optional[str] = None
    year: Optional[int] = None
    is_highlighted: Optional[bool] = None
    linked_event_id: Optional[UUID] = None
    linked_members: Optional[list] = None


class FamilyMilestoneResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    description: Optional[str] = None
    milestone_type: str
    year: Optional[int] = None
    is_highlighted: bool = False
    linked_event_id: Optional[UUID] = None
    linked_members: Optional[list] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Aggregated Timeline Entry ----

class TimelineEntryResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    event_type: str
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    is_highlighted: bool = False
    source: str = "timeline"
    source_id: Optional[str] = None
    linked_members: Optional[list] = None
    linked_stories: Optional[list] = None
    linked_recipes: Optional[list] = None
    linked_documents: Optional[list] = None
    linked_traditions: Optional[list] = None
    linked_businesses: Optional[list] = None
    linked_heirlooms: Optional[list] = None
    linked_media: Optional[list] = None
    created_by: Optional[str] = None
    created_by_relationship: Optional[str] = None
    created_at: datetime


class MasterTimelineResponse(BaseModel):
    entries: list[TimelineEntryResponse]
    total: int
    decades: list[str]
    event_types: list[str]


class LifeJourneyResponse(BaseModel):
    member_name: str
    member_id: UUID
    entries: list[TimelineEntryResponse]


class TimelineDashboardWidgetResponse(BaseModel):
    recent_additions: list[TimelineEntryResponse]
    upcoming_anniversaries: list[TimelineEntryResponse]
    this_day: list[TimelineEntryResponse]
    recent_contributions: list[TimelineEntryResponse]


class BranchTimelineResponse(BaseModel):
    branch_name: str
    branch_id: Optional[UUID] = None
    entries: list[TimelineEntryResponse]


class FamilyGrowthPoint(BaseModel):
    year: int
    member_count: int


class FamilyGrowthResponse(BaseModel):
    growth: list[FamilyGrowthPoint]


# ============================================================
# Sprint 6 — Event Management System
# ============================================================

EVENT_STATUSES = ["planned", "ongoing", "completed", "cancelled"]
EVENT_TYPES_FULL = [
    "family_reunion", "wedding", "birthday", "anniversary",
    "religious", "festival_gathering", "community_event",
    "business_celebration", "memorial_service", "custom",
]


# ---- Extended FamilyEvent ----

class FamilyEventCreateExtended(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    event_type: str = Field(..., max_length=50)
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    location: Optional[str] = None
    organizer_id: Optional[UUID] = None
    visibility: str = "family_only"
    cover_image: Optional[str] = None
    status: str = "planned"
    associated_members: Optional[list] = None
    associated_branches: Optional[list] = None
    is_reunion: bool = False
    is_highlighted: bool = False
    schedule: Optional[dict] = None
    budget_total: Optional[float] = None


class FamilyEventUpdateExtended(BaseModel):
    title: Optional[str] = None
    event_type: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    location: Optional[str] = None
    organizer_id: Optional[UUID] = None
    visibility: Optional[str] = None
    cover_image: Optional[str] = None
    status: Optional[str] = None
    associated_members: Optional[list] = None
    associated_branches: Optional[list] = None
    is_reunion: Optional[bool] = None
    is_highlighted: Optional[bool] = None
    schedule: Optional[dict] = None
    budget_total: Optional[float] = None


class FamilyEventResponseExtended(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    event_type: str
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    location: Optional[str] = None
    organizer_id: Optional[UUID] = None
    visibility: str = "family_only"
    cover_image: Optional[str] = None
    status: str = "planned"
    associated_members: Optional[list] = None
    associated_branches: Optional[list] = None
    is_reunion: bool = False
    is_highlighted: bool = False
    schedule: Optional[dict] = None
    budget_total: Optional[float] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- EventGuest ----

class EventGuestCreate(BaseModel):
    member_id: UUID
    rsvp_status: str = "pending"
    invited_via: Optional[str] = None
    notes: Optional[str] = None


class EventGuestUpdate(BaseModel):
    rsvp_status: Optional[str] = None
    notes: Optional[str] = None


class EventGuestResponse(BaseModel):
    id: UUID
    event_id: UUID
    member_id: UUID
    rsvp_status: str
    invited_via: Optional[str] = None
    invited_by: Optional[str] = None
    notes: Optional[str] = None
    responded_at: Optional[datetime] = None
    created_at: datetime
    member_name: Optional[str] = None
    member_photo: Optional[str] = None
    relationship: Optional[str] = None

    class Config:
        from_attributes = True


# ---- EventDiscussion ----

class EventDiscussionCreate(BaseModel):
    content: str = Field(..., min_length=1)
    parent_id: Optional[UUID] = None


class EventDiscussionResponse(BaseModel):
    id: UUID
    event_id: UUID
    author_id: Optional[UUID] = None
    content: str
    parent_id: Optional[UUID] = None
    created_at: datetime
    author_name: Optional[str] = None
    replies: list["EventDiscussionResponse"] = []

    class Config:
        from_attributes = True


# ---- EventTask ----

class EventTaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    assignee_id: Optional[UUID] = None
    status: str = "pending"
    due_date: Optional[str] = None


class EventTaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assignee_id: Optional[UUID] = None
    status: Optional[str] = None
    due_date: Optional[str] = None


class EventTaskResponse(BaseModel):
    id: UUID
    event_id: UUID
    title: str
    description: Optional[str] = None
    assignee_id: Optional[UUID] = None
    status: str
    due_date: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    assignee_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- EventBudgetItem ----

class EventBudgetItemCreate(BaseModel):
    category: str = Field(..., max_length=50)
    description: Optional[str] = None
    amount: float = Field(..., ge=0)
    paid_by: Optional[str] = None


class EventBudgetItemUpdate(BaseModel):
    category: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    paid_by: Optional[str] = None


class EventBudgetItemResponse(BaseModel):
    id: UUID
    event_id: UUID
    category: str
    description: Optional[str] = None
    amount: float
    paid_by: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- EventMedia ----

class EventMediaCreate(BaseModel):
    media_type: str = Field(..., max_length=20)
    file_url: str = Field(..., max_length=500)
    caption: Optional[str] = None


class EventMediaResponse(BaseModel):
    id: UUID
    event_id: UUID
    media_type: str
    file_url: str
    caption: Optional[str] = None
    uploaded_by: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- EventAnnouncement ----

class EventAnnouncementCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: Optional[str] = None


class EventAnnouncementResponse(BaseModel):
    id: UUID
    event_id: UUID
    title: str
    content: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- BranchParticipation ----

class BranchParticipationCreate(BaseModel):
    branch_id: UUID
    attendance_count: int = 0


class BranchParticipationUpdate(BaseModel):
    attendance_count: Optional[int] = None
    participation_pct: Optional[float] = None
    contribution_pct: Optional[float] = None


class BranchParticipationResponse(BaseModel):
    id: UUID
    event_id: UUID
    branch_id: UUID
    attendance_count: int
    participation_pct: Optional[float] = None
    contribution_pct: Optional[float] = None
    created_at: datetime
    branch_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- EventArchive ----

class EventArchiveCreate(BaseModel):
    is_permanent: bool = False
    archive_metadata: Optional[dict] = None


class EventArchiveResponse(BaseModel):
    id: UUID
    event_id: UUID
    archive_metadata: Optional[dict] = None
    is_permanent: bool = False
    archived_at: datetime

    class Config:
        from_attributes = True


# ---- CalendarEntry ----

class CalendarEntryCreate(BaseModel):
    entry_type: str = Field(..., max_length=50)
    title: str = Field(..., min_length=1, max_length=255)
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    linked_member_id: Optional[UUID] = None
    auto_generated: bool = False
    recurrence: Optional[str] = None


class CalendarEntryUpdate(BaseModel):
    title: Optional[str] = None
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    recurrence: Optional[str] = None


class CalendarEntryResponse(BaseModel):
    id: UUID
    family_id: UUID
    event_id: Optional[UUID] = None
    entry_type: str
    title: str
    event_date: Optional[str] = None
    event_year: Optional[int] = None
    linked_member_id: Optional[UUID] = None
    auto_generated: bool = False
    recurrence: Optional[str] = None
    created_at: datetime
    linked_member_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Aggregated Responses ----

class EventDetailResponse(BaseModel):
    event: FamilyEventResponseExtended
    guests: list[EventGuestResponse] = []
    discussions: list[EventDiscussionResponse] = []
    tasks: list[EventTaskResponse] = []
    budget_items: list[EventBudgetItemResponse] = []
    media_items: list[EventMediaResponse] = []
    announcements: list[EventAnnouncementResponse] = []
    branch_participations: list[BranchParticipationResponse] = []
    archives: list[EventArchiveResponse] = []

    class Config:
        from_attributes = True


class EventCenterResponse(BaseModel):
    upcoming: list[FamilyEventResponseExtended]
    ongoing: list[FamilyEventResponseExtended]
    past: list[FamilyEventResponseExtended]
    reunions: list[FamilyEventResponseExtended]
    total: int


class CalendarResponse(BaseModel):
    entries: list[CalendarEntryResponse]
    total: int
    months: list[str]


class BirthdayAnniversaryEngineResponse(BaseModel):
    generated: int
    entries: list[CalendarEntryResponse]
