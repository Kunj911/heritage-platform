from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


# ---- FamilyBranch ----

class FamilyBranchCreate(BaseModel):
    branch_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    founder_id: Optional[UUID] = None
    founding_date: Optional[str] = None
    location: Optional[str] = None
    parent_branch_id: Optional[UUID] = None
    status: str = "active"
    branch_story: Optional[str] = None
    branch_photos: Optional[list] = None
    branch_documents: Optional[list] = None


class FamilyBranchUpdate(BaseModel):
    branch_name: Optional[str] = None
    description: Optional[str] = None
    founder_id: Optional[UUID] = None
    founding_date: Optional[str] = None
    location: Optional[str] = None
    parent_branch_id: Optional[UUID] = None
    status: Optional[str] = None
    branch_story: Optional[str] = None
    branch_photos: Optional[list] = None
    branch_documents: Optional[list] = None


class FamilyBranchResponse(BaseModel):
    id: UUID
    family_id: UUID
    branch_name: str
    description: Optional[str] = None
    founder_id: Optional[UUID] = None
    founding_date: Optional[str] = None
    location: Optional[str] = None
    parent_branch_id: Optional[UUID] = None
    status: str
    branch_story: Optional[str] = None
    branch_photos: Optional[list] = None
    branch_documents: Optional[list] = None
    created_at: datetime
    updated_at: datetime
    founder_name: Optional[str] = None
    parent_branch_name: Optional[str] = None
    child_count: int = 0
    member_count: int = 0

    class Config:
        from_attributes = True


# ---- BranchMember ----

class BranchMemberCreate(BaseModel):
    member_id: UUID
    role: Optional[str] = None
    joined_date: Optional[str] = None


class BranchMemberResponse(BaseModel):
    id: UUID
    branch_id: UUID
    member_id: UUID
    role: Optional[str] = None
    joined_date: Optional[str] = None
    created_at: datetime
    member_name: Optional[str] = None
    member_photo: Optional[str] = None

    class Config:
        from_attributes = True


# ---- BranchMigration ----

class BranchMigrationCreate(BaseModel):
    from_location: str = Field(..., min_length=1, max_length=255)
    to_location: str = Field(..., min_length=1, max_length=255)
    migration_year: Optional[int] = None
    description: Optional[str] = None
    migration_type: str = "city"


class BranchMigrationResponse(BaseModel):
    id: UUID
    branch_id: UUID
    from_location: str
    to_location: str
    migration_year: Optional[int] = None
    description: Optional[str] = None
    migration_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- BranchAchievement ----

class BranchAchievementCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    achievement_type: str = Field(..., max_length=50)
    year: Optional[int] = None


class BranchAchievementResponse(BaseModel):
    id: UUID
    branch_id: UUID
    title: str
    description: Optional[str] = None
    achievement_type: str
    year: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- BranchTimelineEvent ----

class BranchTimelineEventCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_year: Optional[int] = None
    event_type: str = "milestone"


class BranchTimelineEventResponse(BaseModel):
    id: UUID
    branch_id: UUID
    title: str
    description: Optional[str] = None
    event_year: Optional[int] = None
    event_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- BranchMedia ----

class BranchMediaCreate(BaseModel):
    media_type: str = Field(..., max_length=20)
    file_url: str = Field(..., max_length=500)
    caption: Optional[str] = None


class BranchMediaResponse(BaseModel):
    id: UUID
    branch_id: UUID
    media_type: str
    file_url: str
    caption: Optional[str] = None
    uploaded_by: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- BranchDocument ----

class BranchDocumentCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    file_url: Optional[str] = None
    document_type: str = Field(..., max_length=50)


class BranchDocumentResponse(BaseModel):
    id: UUID
    branch_id: UUID
    title: str
    description: Optional[str] = None
    file_url: Optional[str] = None
    document_type: str
    uploaded_by: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---- BranchHeritageScore ----

class BranchHeritageScoreResponse(BaseModel):
    id: UUID
    branch_id: UUID
    stories_score: int = 0
    recipes_score: int = 0
    events_score: int = 0
    archive_score: int = 0
    migration_score: int = 0
    heirlooms_score: int = 0
    photos_score: int = 0
    documents_score: int = 0
    total_score: int = 0
    calculated_at: datetime

    class Config:
        from_attributes = True


# ---- Branch Dashboard ----

class BranchDashboardResponse(BaseModel):
    branch: FamilyBranchResponse
    member_count: int = 0
    timeline_count: int = 0
    migration_count: int = 0
    achievement_count: int = 0
    media_count: int = 0
    document_count: int = 0
    total_score: int = 0
    recent_activity: list[BranchTimelineEventResponse] = []
    upcoming_events: list[Any] = []
    migration_summary: Optional[dict[str, Any]] = None
    timeline_highlights: list[BranchTimelineEventResponse] = []


# ---- Branch Hierarchy ----

class BranchHierarchyNode(BaseModel):
    id: UUID
    branch_name: str
    description: Optional[str] = None
    location: Optional[str] = None
    status: str
    member_count: int = 0
    child_branches: list["BranchHierarchyNode"] = []

    class Config:
        from_attributes = True


# ---- Branch Insights ----

class BranchInsightsResponse(BaseModel):
    largest_branch: Optional[FamilyBranchResponse] = None
    fastest_growing_branch: Optional[FamilyBranchResponse] = None
    oldest_branch: Optional[FamilyBranchResponse] = None
    most_active_branch: Optional[FamilyBranchResponse] = None
    most_preserved_branch: Optional[FamilyBranchResponse] = None
    most_documented_branch: Optional[FamilyBranchResponse] = None
    total_branches: int = 0


# ---- Branch Contributions ----

class BranchContributionsResponse(BaseModel):
    branch_id: UUID
    branch_name: str
    stories_count: int = 0
    recipes_count: int = 0
    events_count: int = 0
    archive_count: int = 0
    migration_count: int = 0
    heirlooms_count: int = 0
    photos_count: int = 0
    documents_count: int = 0
    total_contributions: int = 0


# ---- Viewer-Centric Branch View ----

class ViewerBranchContext(BaseModel):
    your_branch: Optional[FamilyBranchResponse] = None
    related_branches: list[FamilyBranchResponse] = []
    nearby_branches: list[FamilyBranchResponse] = []
    ancestral_branch: Optional[FamilyBranchResponse] = None
    descendant_branches: list[FamilyBranchResponse] = []


# ---- Branch Search ----

class BranchSearchResponse(BaseModel):
    results: list[FamilyBranchResponse]
    total: int
    query: str
