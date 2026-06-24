import uuid
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class SearchRequestSchema(BaseModel):
    query_text: Optional[str] = Field(default=None, description="Keywords to match against title, tags, description, etc.")
    categories: Optional[List[str]] = Field(default=None, description="Filter results by category names")
    tags: Optional[List[str]] = Field(default=None, description="Filter results by tag names")
    heritage_type: Optional[str] = Field(default=None, description="Filter by heritage type: tangible or intangible")
    preservation_status: Optional[str] = Field(default=None, description="Filter by preservation status")
    historical_period: Optional[str] = Field(default=None, description="Filter by historical period name")
    page: int = Field(default=1, ge=1, description="Page number for pagination")
    size: int = Field(default=10, ge=1, le=100, description="Page size for pagination")

class GeoSearchRequestSchema(BaseModel):
    latitude: Optional[float] = Field(default=None, ge=-90, le=90, description="Center coordinate latitude")
    longitude: Optional[float] = Field(default=None, ge=-180, le=180, description="Center coordinate longitude")
    radius_km: Optional[float] = Field(default=None, gt=0, description="Radius distance in kilometers")
    min_latitude: Optional[float] = Field(default=None, ge=-90, le=90, description="Bounding box min latitude")
    max_latitude: Optional[float] = Field(default=None, ge=-90, le=90, description="Bounding box max latitude")
    min_longitude: Optional[float] = Field(default=None, ge=-180, le=180, description="Bounding box min longitude")
    max_longitude: Optional[float] = Field(default=None, ge=-180, le=180, description="Bounding box max longitude")
    page: int = Field(default=1, ge=1, description="Page number for pagination")
    size: int = Field(default=10, ge=1, le=100, description="Page size for pagination")

class SearchClickRequestSchema(BaseModel):
    query_id: uuid.UUID = Field(..., description="ID of the search query that yielded the clicked result")
    clicked_id: uuid.UUID = Field(..., description="ID of the clicked asset")
    clicked_type: str = Field(..., description="Type of the asset clicked (e.g. heritage_asset, media_asset)")
    position: int = Field(default=0, ge=0, description="Zero-based ranking index position of the click in search results")

class SearchAssetResponseSchema(BaseModel):
    id: str
    score: float
    title: str
    slug: str
    summary: Optional[str] = None
    heritage_type: str
    preservation_status: str
    category: Optional[str] = None
    tags: List[str] = []
    historical_period: Optional[str] = None
    location: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None
    type: Optional[str] = None
    family_id: Optional[str] = None
    relationship_to_viewer: Optional[str] = None

class SearchResponseSchema(BaseModel):
    query_id: str
    took_ms: int
    total: int
    results: List[SearchAssetResponseSchema]
    facets: Dict[str, Dict[str, int]]

class RelatedAssetResponseSchema(BaseModel):
    id: str
    title: str
    slug: str
    summary: Optional[str] = None
    heritage_type: str
    score: float

class AutocompleteResponseSchema(BaseModel):
    suggestions: List[str]
