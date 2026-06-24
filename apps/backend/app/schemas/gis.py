import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ProtectedZoneCreateSchema(BaseModel):
    name: str = Field(..., max_length=255, description="Descriptive name of the protection zone")
    zone_type: str = Field("protected", description="Type of zone: protected, restricted, sensitive, research_only, public")
    wkt_geometry: str = Field(..., description="Well-Known Text (WKT) string representation (e.g. POLYGON((...)))")
    description: Optional[str] = Field(default=None, description="Optional detail regarding boundaries or reasons")
    status: str = Field("active", description="Status of the zone (active, inactive)")

class ProtectedZoneResponseSchema(BaseModel):
    id: uuid.UUID
    name: str
    zone_type: str
    geometry: str = Field(..., description="WKT string representation of the geometry")
    description: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class GeofenceCreateSchema(BaseModel):
    name: str = Field(..., max_length=255, description="Name of the geofence boundary")
    heritage_asset_id: uuid.UUID = Field(..., description="Reference ID of the linked heritage asset")
    latitude: float = Field(..., ge=-90, le=90, description="Center coordinate latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Center coordinate longitude")
    radius_meters: float = Field(..., gt=0, description="Radius boundary in meters")
    trigger_type: str = Field("enter", description="Transition trigger type (enter, exit, dwell)")

class GeofenceResponseSchema(BaseModel):
    id: uuid.UUID
    name: str
    heritage_asset_id: uuid.UUID
    radius_meters: Optional[float] = None
    trigger_type: str
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class RadiusSearchRequestSchema(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_meters: float = Field(..., gt=0)

class BoundingBoxRequestSchema(BaseModel):
    north: float = Field(..., ge=-90, le=90)
    south: float = Field(..., ge=-90, le=90)
    east: float = Field(..., ge=-180, le=180)
    west: float = Field(..., ge=-180, le=180)

class MapAssetResponseSchema(BaseModel):
    id: str
    asset_code: str
    title: str
    slug: str
    summary: Optional[str] = None
    heritage_type: str
    preservation_status: str
    category_id: Optional[str] = None
    category_name: Optional[str] = None

class MapLocationResponseSchema(BaseModel):
    id: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str

class RadiusSearchResponseItemSchema(BaseModel):
    distance_meters: float
    asset: MapAssetResponseSchema
    location: MapLocationResponseSchema

class BoundingBoxResponseItemSchema(BaseModel):
    asset: MapAssetResponseSchema
    location: MapLocationResponseSchema

class ClusterResponseSchema(BaseModel):
    cluster_id: str
    latitude: float
    longitude: float
    asset_count: int
    asset_ids: List[str] = []

class LayerResponseSchema(BaseModel):
    id: uuid.UUID
    name: str
    layer_type: str
    visibility: bool
    configuration: Dict[str, Any] = {}

    class Config:
        from_attributes = True

class GeofenceCheckRequestSchema(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    previous_inside_fences: List[str] = Field(default_factory=list, description="IDs of fences the user was previously inside")

class GeofenceTriggerEventSchema(BaseModel):
    geofence_id: uuid.UUID
    name: str
    transition: str
    distance_meters: float
    trigger_type: str
    active_trigger: bool
