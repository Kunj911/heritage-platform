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
    Table,
    Text,
    Index,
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

# Many-to-many relationship association tables
asset_tags = Table(
    "asset_tags",
    Base.metadata,
    Column("asset_id", Uuid, ForeignKey("heritage_assets.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Uuid, ForeignKey("heritage_tags.id", ondelete="CASCADE"), primary_key=True)
)

asset_collections = Table(
    "asset_collections",
    Base.metadata,
    Column("asset_id", Uuid, ForeignKey("heritage_assets.id", ondelete="CASCADE"), primary_key=True),
    Column("collection_id", Uuid, ForeignKey("heritage_collections.id", ondelete="CASCADE"), primary_key=True)
)

class HistoricalPeriod(Base):
    __tablename__ = "historical_periods"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    parent_period_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("historical_periods.id", ondelete="SET NULL"), nullable=True)
    ordering: Mapped[int] = mapped_column(Integer, default=0)
    metadata_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    parent_period = relationship("HistoricalPeriod", remote_side=[id], backref="child_periods")
    assets = relationship("HeritageAsset", back_populates="historical_period")

class Location(Base):
    __tablename__ = "locations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Conditional PostGIS geometry vs. SQLite fallback type definition
    if "sqlite" in settings.DATABASE_URL:
        geom = mapped_column(SQLiteGeometry, nullable=True)
    else:
        from geoalchemy2 import Geometry
        geom = mapped_column(Geometry(geometry_type='POINT', srid=4326), nullable=True)

    address: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    assets = relationship("HeritageAsset", back_populates="location")

class HeritageCategory(Base):
    __tablename__ = "heritage_categories"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    parent_category_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("heritage_categories.id", ondelete="SET NULL"), nullable=True)

    parent_category = relationship("HeritageCategory", remote_side=[id], backref="child_categories")
    assets = relationship("HeritageAsset", back_populates="category")

class HeritageTag(Base):
    __tablename__ = "heritage_tags"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)

    assets = relationship("HeritageAsset", secondary=asset_tags, back_populates="tags")

class HeritageAsset(Base):
    __tablename__ = "heritage_assets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    asset_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    summary: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # heritage_type: "tangible" / "intangible"
    heritage_type: Mapped[str] = mapped_column(String(50), default="tangible", index=True)
    
    # status: "draft", "published", "archived"
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)

    # preservation_status: "intact", "damaged", "destroyed", "endangered", "under_restoration"
    preservation_status: Mapped[str] = mapped_column(String(50), default="intact", index=True)
    
    # visibility_level: "public", "restricted", "private"
    visibility_level: Mapped[str] = mapped_column(String(50), default="public")
    
    # verification_status: "pending", "verified", "rejected"
    verification_status: Mapped[str] = mapped_column(String(50), default="pending", index=True)
    
    family_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("families.id", ondelete="SET NULL"), nullable=True)
    category_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("heritage_categories.id", ondelete="SET NULL"), nullable=True)
    historical_period_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("historical_periods.id", ondelete="SET NULL"), nullable=True)
    location_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)

    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    category = relationship("HeritageCategory", back_populates="assets")
    historical_period = relationship("HistoricalPeriod", back_populates="assets")
    location = relationship("Location", back_populates="assets")
    
    intangible_details = relationship("IntangibleHeritage", back_populates="asset", uselist=False, cascade="all, delete-orphan", lazy="selectin")
    tags = relationship("HeritageTag", secondary=asset_tags, back_populates="assets", lazy="selectin")
    collections = relationship("HeritageCollection", secondary=asset_collections, back_populates="assets")

class IntangibleHeritage(Base):
    __tablename__ = "intangible_heritage"

    heritage_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("heritage_assets.id", ondelete="CASCADE"), primary_key=True)
    
    # practice_frequency: daily, annual, occasional, etc.
    practice_frequency: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    associated_community: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # threat_level: low, medium, high, critical
    threat_level: Mapped[str] = mapped_column(String(50), default="low")
    
    # documentation_status: undocumented, partially_documented, fully_documented
    documentation_status: Mapped[str] = mapped_column(String(100), default="undocumented")

    asset = relationship("HeritageAsset", back_populates="intangible_details")

class HeritageCollection(Base):
    __tablename__ = "heritage_collections"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    assets = relationship("HeritageAsset", secondary=asset_collections, back_populates="collections")
