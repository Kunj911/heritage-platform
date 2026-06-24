from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


class FamilyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    origin_culture: Optional[str] = None
    primary_language: Optional[str] = None
    cuisine_type: Optional[str] = None
    family_crest_url: Optional[str] = None
    description: Optional[str] = None


class FamilyUpdate(BaseModel):
    name: Optional[str] = None
    origin_culture: Optional[str] = None
    primary_language: Optional[str] = None
    cuisine_type: Optional[str] = None
    family_crest_url: Optional[str] = None
    description: Optional[str] = None


class FamilyResponse(BaseModel):
    id: UUID
    name: str
    origin_culture: Optional[str] = None
    primary_language: Optional[str] = None
    cuisine_type: Optional[str] = None
    family_crest_url: Optional[str] = None
    description: Optional[str] = None
    created_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FamilyMemberCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: Optional[str] = None
    relationship_type: str = Field(..., max_length=50)
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    biography: Optional[str] = None
    photo_url: Optional[str] = None
    generation: Optional[int] = None
    parent_id: Optional[UUID] = None


class FamilyMemberResponse(BaseModel):
    id: UUID
    family_id: UUID
    user_id: Optional[UUID] = None
    first_name: str
    last_name: Optional[str] = None
    relationship_type: str
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    biography: Optional[str] = None
    photo_url: Optional[str] = None
    generation: Optional[int] = None
    parent_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FamilyTraditionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., max_length=50)
    description: Optional[str] = None
    frequency: Optional[str] = None
    origin_story: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None


class FamilyTraditionResponse(BaseModel):
    id: UUID
    family_id: UUID
    name: str
    category: str
    description: Optional[str] = None
    frequency: Optional[str] = None
    origin_story: Optional[str] = None
    media_urls: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FamilyStoryCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    narrative: Optional[str] = None
    storyteller_id: Optional[UUID] = None
    era: Optional[str] = None
    location_id: Optional[UUID] = None
    media_urls: Optional[dict[str, Any]] = None


class FamilyStoryResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    narrative: Optional[str] = None
    storyteller_id: Optional[UUID] = None
    era: Optional[str] = None
    location_id: Optional[UUID] = None
    media_urls: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FamilyMigrationCreate(BaseModel):
    migration_title: Optional[str] = None
    person_id: Optional[UUID] = None
    from_location: str = Field(..., max_length=255)
    to_location: str = Field(..., max_length=255)
    year: Optional[int] = None
    migration_date: Optional[str] = None
    reason: Optional[str] = None
    story: Optional[str] = None
    photos: Optional[dict[str, Any]] = None
    documents: Optional[dict[str, Any]] = None


class FamilyMigrationUpdate(BaseModel):
    migration_title: Optional[str] = None
    person_id: Optional[UUID] = None
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    year: Optional[int] = None
    migration_date: Optional[str] = None
    reason: Optional[str] = None
    story: Optional[str] = None
    photos: Optional[dict[str, Any]] = None
    documents: Optional[dict[str, Any]] = None


class FamilyMigrationResponse(BaseModel):
    id: UUID
    family_id: UUID
    migration_title: Optional[str] = None
    person_id: Optional[UUID] = None
    from_location: str
    to_location: str
    year: Optional[int] = None
    migration_date: Optional[str] = None
    reason: Optional[str] = None
    story: Optional[str] = None
    photos: Optional[dict[str, Any]] = None
    documents: Optional[dict[str, Any]] = None
    created_by: Optional[str] = None
    created_by_relationship: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FamilyRecipeCreate(BaseModel):
    family_id: UUID
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    ingredients: Optional[dict[str, Any]] = None
    instructions: Optional[str] = None
    cooking_time: Optional[int] = None
    serving_size: Optional[int] = None
    origin_region: Optional[str] = None
    created_by_member_id: Optional[UUID] = None
    visibility: str = "family_only"
    cover_image: Optional[str] = None
    recipe_video: Optional[str] = None
    generation_source: Optional[str] = None
    family_branch_id: Optional[UUID] = None
    is_featured: bool = False


class FamilyRecipeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    ingredients: Optional[dict[str, Any]] = None
    instructions: Optional[str] = None
    cooking_time: Optional[int] = None
    serving_size: Optional[int] = None
    origin_region: Optional[str] = None
    created_by_member_id: Optional[UUID] = None
    visibility: Optional[str] = None
    cover_image: Optional[str] = None
    recipe_video: Optional[str] = None
    generation_source: Optional[str] = None
    family_branch_id: Optional[UUID] = None
    is_featured: Optional[bool] = None


class FamilyRecipeResponse(BaseModel):
    id: UUID
    family_id: UUID
    title: str
    description: Optional[str] = None
    ingredients: Optional[dict[str, Any]] = None
    instructions: Optional[str] = None
    cooking_time: Optional[int] = None
    serving_size: Optional[int] = None
    origin_region: Optional[str] = None
    created_by_member_id: Optional[UUID] = None
    created_by_relationship: Optional[str] = None
    visibility: str = "family_only"
    cover_image: Optional[str] = None
    recipe_video: Optional[str] = None
    generation_source: Optional[str] = None
    family_branch_id: Optional[UUID] = None
    is_featured: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FamilyOccupationCreate(BaseModel):
    occupation_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    generation_practiced: Optional[str] = None


class FamilyOccupationResponse(BaseModel):
    id: UUID
    family_id: UUID
    occupation_name: str
    description: Optional[str] = None
    generation_practiced: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
