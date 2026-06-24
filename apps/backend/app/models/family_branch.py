import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, ForeignKey, Text, Index, Uuid, JSON, Float,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class FamilyBranch(Base):
    __tablename__ = "family_branches"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    branch_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    founder_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    founding_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    parent_branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(50), default="active")
    branch_story: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    branch_photos: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    branch_documents: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", back_populates="branches")
    founder = relationship("FamilyMember", foreign_keys=[founder_id])
    parent_branch = relationship("FamilyBranch", remote_side=[id], back_populates="child_branches")

    child_branches = relationship("FamilyBranch", back_populates="parent_branch",
                                  cascade="all, delete-orphan")
    members = relationship("BranchMember", back_populates="branch", cascade="all, delete-orphan")
    migrations = relationship("BranchMigration", back_populates="branch", cascade="all, delete-orphan")
    achievements = relationship("BranchAchievement", back_populates="branch", cascade="all, delete-orphan")
    timeline_events = relationship("BranchTimelineEvent", back_populates="branch", cascade="all, delete-orphan")
    media_items = relationship("BranchMedia", back_populates="branch", cascade="all, delete-orphan")
    documents = relationship("BranchDocument", back_populates="branch", cascade="all, delete-orphan")
    heritage_scores = relationship("BranchHeritageScore", back_populates="branch", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_family_branches_family_id", "family_id"),
        Index("ix_family_branches_parent", "parent_branch_id"),
        Index("ix_family_branches_status", "status"),
    )


class BranchMember(Base):
    __tablename__ = "branch_members"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False
    )
    member_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    joined_date: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="members")
    member = relationship("FamilyMember", foreign_keys=[member_id])

    __table_args__ = (
        Index("ix_branch_members_branch", "branch_id"),
        Index("ix_branch_members_member", "member_id"),
        Index("ix_branch_members_branch_member", "branch_id", "member_id", unique=True),
    )


class BranchMigration(Base):
    __tablename__ = "branch_migrations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False
    )
    from_location: Mapped[str] = mapped_column(String(255), nullable=False)
    to_location: Mapped[str] = mapped_column(String(255), nullable=False)
    migration_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    migration_type: Mapped[str] = mapped_column(String(50), default="city")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="migrations")

    __table_args__ = (
        Index("ix_branch_migrations_branch", "branch_id"),
    )


class BranchAchievement(Base):
    __tablename__ = "branch_achievements"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    achievement_type: Mapped[str] = mapped_column(String(50), nullable=False)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="achievements")

    __table_args__ = (
        Index("ix_branch_achievements_branch", "branch_id"),
        Index("ix_branch_achievements_type", "branch_id", "achievement_type"),
    )


class BranchTimelineEvent(Base):
    __tablename__ = "branch_timeline_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    event_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(50), default="milestone")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="timeline_events")

    __table_args__ = (
        Index("ix_branch_timeline_branch_year", "branch_id", "event_year"),
        Index("ix_branch_timeline_type", "branch_id", "event_type"),
    )


class BranchMedia(Base):
    __tablename__ = "branch_media"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False
    )
    media_type: Mapped[str] = mapped_column(String(20), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uploaded_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="media_items")

    __table_args__ = (
        Index("ix_branch_media_branch", "branch_id"),
        Index("ix_branch_media_type", "branch_id", "media_type"),
    )


class BranchDocument(Base):
    __tablename__ = "branch_documents"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    document_type: Mapped[str] = mapped_column(String(50), nullable=False)
    uploaded_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="documents")

    __table_args__ = (
        Index("ix_branch_documents_branch", "branch_id"),
        Index("ix_branch_documents_type", "branch_id", "document_type"),
    )


class BranchHeritageScore(Base):
    __tablename__ = "branch_heritage_scores"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    branch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    stories_score: Mapped[int] = mapped_column(Integer, default=0)
    recipes_score: Mapped[int] = mapped_column(Integer, default=0)
    events_score: Mapped[int] = mapped_column(Integer, default=0)
    archive_score: Mapped[int] = mapped_column(Integer, default=0)
    migration_score: Mapped[int] = mapped_column(Integer, default=0)
    heirlooms_score: Mapped[int] = mapped_column(Integer, default=0)
    photos_score: Mapped[int] = mapped_column(Integer, default=0)
    documents_score: Mapped[int] = mapped_column(Integer, default=0)
    total_score: Mapped[int] = mapped_column(Integer, default=0)
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    branch = relationship("FamilyBranch", back_populates="heritage_scores")

    __table_args__ = (
        Index("ix_branch_heritage_scores_branch", "branch_id"),
        Index("ix_branch_heritage_scores_total", "total_score"),
    )
