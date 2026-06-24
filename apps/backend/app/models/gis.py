import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Uuid,
    JSON,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.types import UserDefinedType
from app.core.database import Base
from app.core.config import settings

# Custom type fallback for SQLite in-memory testing
class SQLiteGeometry(UserDefinedType):
    def get_col_spec(self, **kw):
        return "TEXT"

class ProtectedZone(Base):
    __tablename__ = "protected_zones"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # zone_type: protected, restricted, sensitive, research_only, public
    zone_type: Mapped[str] = mapped_column(String(50), default="protected", index=True)
    
    # geometry check: SQLite TEXT vs PostGIS Geometry
    if "sqlite" in settings.DATABASE_URL:
        geometry = mapped_column(SQLiteGeometry, nullable=False)
    else:
        from geoalchemy2 import Geometry
        geometry = mapped_column(Geometry(geometry_type='GEOMETRY', srid=4326), nullable=False)

    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # status: active, inactive
    status: Mapped[str] = mapped_column(String(50), default="active", index=True)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)


class Geofence(Base):
    __tablename__ = "geofences"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    heritage_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("heritage_assets.id", ondelete="CASCADE"), nullable=False, index=True)
    
    if "sqlite" in settings.DATABASE_URL:
        geometry = mapped_column(SQLiteGeometry, nullable=False)
    else:
        from geoalchemy2 import Geometry
        geometry = mapped_column(Geometry(geometry_type='GEOMETRY', srid=4326), nullable=False)

    radius_meters: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # trigger_type: enter, exit, dwell
    trigger_type: Mapped[str] = mapped_column(String(50), default="enter", index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationship to HeritageAsset
    heritage_asset = relationship("HeritageAsset")


class SpatialEvent(Base):
    __tablename__ = "spatial_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    
    # event_type: map_viewed, radius_search, bounding_box_search, nearby_discovery, cluster_request
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    
    # Storing latitude, longitude, and query inputs
    coordinates_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    zoom_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    result_count: Mapped[int] = mapped_column(Integer, default=0)
    response_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationship to User
    user = relationship("User")


class MapLayer(Base):
    __tablename__ = "map_layers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # layer_type: assets, intangible, zones, boundaries, tourism
    layer_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    visibility: Mapped[bool] = mapped_column(Boolean, default=True)
    configuration: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)


class LocationCluster(Base):
    __tablename__ = "location_clusters"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    zoom_level: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    cluster_id: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    
    if "sqlite" in settings.DATABASE_URL:
        geom = mapped_column(SQLiteGeometry, nullable=False)
    else:
        from geoalchemy2 import Geometry
        geom = mapped_column(Geometry(geometry_type='POINT', srid=4326), nullable=False)

    asset_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    asset_ids: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
