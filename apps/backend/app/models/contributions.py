import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    DateTime,
    ForeignKey,
    Text,
    Index,
    Uuid,
    JSON,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base

class Contribution(Base):
    __tablename__ = "contributions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    heritage_asset_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("heritage_assets.id", ondelete="SET NULL"), nullable=True, index=True)
    contributor_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    change_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False) # Snapshot payload representing fields change
    
    # status: draft, submitted, under_review, changes_requested, approved, rejected, published, archived
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)
    
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Audit columns
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    contributor = relationship("User", foreign_keys=[contributor_id])
    asset = relationship("HeritageAsset", foreign_keys=[heritage_asset_id])
    versions = relationship("ContributionVersion", back_populates="contribution", cascade="all, delete-orphan", order_by="ContributionVersion.version_number")
    reviews = relationship("Review", back_populates="contribution", cascade="all, delete-orphan")
    verifications = relationship("Verification", back_populates="contribution", cascade="all, delete-orphan")

class ContributionVersion(Base):
    __tablename__ = "contribution_versions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    contribution_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("contributions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    snapshot_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    editor_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    contribution = relationship("Contribution", back_populates="versions")
    editor = relationship("User")

class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    contribution_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("contributions.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # decision: approve, reject, changes_requested
    decision: Mapped[str] = mapped_column(String(50), nullable=False)
    comments: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    contribution = relationship("Contribution", back_populates="reviews")
    reviewer = relationship("User")

class Verification(Base):
    __tablename__ = "verifications"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    contribution_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("contributions.id", ondelete="CASCADE"), nullable=False, index=True)
    verifier_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # verification_type: historical_accuracy, location_accuracy, cultural_accuracy
    verification_type: Mapped[str] = mapped_column(String(100), nullable=False)
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # verification_status: verified, rejected, pending
    verification_status: Mapped[str] = mapped_column(String(50), default="pending")
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    contribution = relationship("Contribution", back_populates="verifications")
    verifier = relationship("User")

class ModerationAction(Base):
    __tablename__ = "moderation_actions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    contribution_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, ForeignKey("contributions.id", ondelete="SET NULL"), nullable=True, index=True)
    actor_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # action_type: submitted, approved, rejected, changes_requested, published
    action_type: Mapped[str] = mapped_column(String(100), nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    contribution = relationship("Contribution")
    actor = relationship("User")

class PublicationEvent(Base):
    __tablename__ = "publication_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    contribution_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("contributions.id", ondelete="CASCADE"), nullable=False)
    heritage_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("heritage_assets.id", ondelete="CASCADE"), nullable=False)
    publisher_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    details: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    contribution = relationship("Contribution")
    asset = relationship("HeritageAsset")
    publisher = relationship("User")
