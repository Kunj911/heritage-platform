import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Column,
    String,
    Integer,
    BigInteger,
    ForeignKey,
    Text,
    Index,
    DateTime,
    Uuid,
    JSON,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base

class MediaAsset(Base):
    __tablename__ = "media_assets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    media_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # media_type: image, audio, video, document, model_3d
    media_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    
    storage_key: Mapped[str] = mapped_column(String(500), unique=True, nullable=False, index=True)
    storage_bucket: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_provider: Mapped[str] = mapped_column(String(50), default="r2")
    checksum: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # status: pending_upload, uploaded, processing, virus_scanning, metadata_extraction, approved, rejected, archived
    status: Mapped[str] = mapped_column(String(50), default="pending_upload", index=True)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    uploader = relationship("User", foreign_keys=[uploaded_by], lazy="selectin")
    versions = relationship("MediaVersion", back_populates="media_asset", cascade="all, delete-orphan", order_by="MediaVersion.version_number", lazy="selectin")
    metadata_record = relationship("MediaMetadata", back_populates="media_asset", uselist=False, cascade="all, delete-orphan", lazy="selectin")
    relationships = relationship("MediaRelationship", back_populates="media_asset", cascade="all, delete-orphan", lazy="selectin")
    jobs = relationship("MediaProcessingJob", back_populates="media_asset", cascade="all, delete-orphan", lazy="selectin")

class MediaVersion(Base):
    __tablename__ = "media_versions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    media_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    checksum: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    media_asset = relationship("MediaAsset", back_populates="versions")

class MediaMetadata(Base):
    __tablename__ = "media_metadata"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    media_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    
    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    media_asset = relationship("MediaAsset", back_populates="metadata_record")

class MediaRelationship(Base):
    __tablename__ = "media_relationships"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    media_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Polymorphic fields linking media to other entities
    linked_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True) # "heritage_asset", "contribution", "timeline_event", "ai_record"
    linked_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
    
    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    media_asset = relationship("MediaAsset", back_populates="relationships")

class MediaProcessingJob(Base):
    __tablename__ = "media_processing_jobs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    media_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # job_type: virus_scan, metadata_extraction
    job_type: Mapped[str] = mapped_column(String(50), nullable=False)
    # status: pending, running, completed, failed
    status: Mapped[str] = mapped_column(String(50), default="pending", index=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    media_asset = relationship("MediaAsset", back_populates="jobs")
