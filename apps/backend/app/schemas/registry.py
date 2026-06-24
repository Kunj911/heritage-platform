from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Any

class LocationCreate(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str
    region: Optional[str] = None

class LocationResponse(BaseModel):
    id: UUID
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str
    region: Optional[str] = None

    class Config:
        from_attributes = True

class CategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: Optional[str] = None
    parent_category_id: Optional[UUID] = None

    class Config:
        from_attributes = True

class TagResponse(BaseModel):
    id: UUID
    name: str
    slug: str

    class Config:
        from_attributes = True

class HistoricalPeriodResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    parent_period_id: Optional[UUID] = None
    ordering: int

    class Config:
        from_attributes = True

class IntangibleDetailsSchema(BaseModel):
    practice_frequency: Optional[str] = None
    associated_community: Optional[str] = None
    threat_level: str = "low"
    documentation_status: str = "undocumented"

    class Config:
        from_attributes = True

class HeritageAssetCreate(BaseModel):
    asset_code: str = Field(..., max_length=50)
    title: str = Field(..., min_length=1)
    slug: str = Field(..., min_length=1)
    summary: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    heritage_type: str = "tangible"
    preservation_status: str = "intact"
    visibility_level: str = "public"
    category_id: Optional[UUID] = None
    historical_period_id: Optional[UUID] = None
    location_id: Optional[UUID] = None
    intangible_details: Optional[IntangibleDetailsSchema] = None

class HeritageAssetUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    summary: Optional[str] = None
    description: Optional[str] = None
    preservation_status: Optional[str] = None
    visibility_level: Optional[str] = None
    category_id: Optional[UUID] = None
    historical_period_id: Optional[UUID] = None
    location_id: Optional[UUID] = None
    intangible_details: Optional[IntangibleDetailsSchema] = None

class HeritageAssetResponse(BaseModel):
    id: UUID
    asset_code: str
    title: str
    slug: str
    summary: Optional[str] = None
    description: Optional[str] = None
    heritage_type: str
    preservation_status: str
    visibility_level: str
    verification_status: str
    category_id: Optional[UUID] = None
    historical_period_id: Optional[UUID] = None
    location_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    intangible_details: Optional[IntangibleDetailsSchema] = None

    class Config:
        from_attributes = True
