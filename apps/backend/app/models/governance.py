import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, ForeignKey, Text, Index, Uuid, JSON, Float,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class FamilyMemberRole(Base):
    __tablename__ = "family_member_roles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    family_member_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=True
    )
    assigned_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    family_member = relationship("FamilyMember", foreign_keys=[family_member_id])
    assigner = relationship("FamilyMember", foreign_keys=[assigned_by])

    __table_args__ = (
        Index("ix_fmr_family", "family_id"),
        Index("ix_fmr_member", "family_member_id"),
        Index("ix_fmr_role", "family_id", "role"),
        Index("ix_fmr_branch", "branch_id"),
    )


class VerificationRecord(Base):
    __tablename__ = "verification_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="draft")
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    supporting_evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    submitted_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    verifier = relationship("FamilyMember", foreign_keys=[verified_by])
    submitter = relationship("FamilyMember", foreign_keys=[submitted_by])

    __table_args__ = (
        Index("ix_vr_family", "family_id"),
        Index("ix_vr_content", "content_type", "content_id", unique=True),
        Index("ix_vr_status", "family_id", "status"),
        Index("ix_vr_content_type", "family_id", "content_type"),
    )


class RevisionHistory(Base):
    __tablename__ = "revision_history"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    original_version: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    edited_version: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    editor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    editor_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    edit_reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    editor = relationship("FamilyMember", foreign_keys=[editor_id])

    __table_args__ = (
        Index("ix_rh_family", "family_id"),
        Index("ix_rh_content", "content_type", "content_id"),
        Index("ix_rh_created", "family_id", "created_at"),
    )


class HeritageCustodian(Base):
    __tablename__ = "heritage_custodians"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    family_member_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False
    )
    custodian_type: Mapped[str] = mapped_column(String(50), nullable=False)
    branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=True
    )
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    family_member = relationship("FamilyMember", foreign_keys=[family_member_id])

    __table_args__ = (
        Index("ix_hc_family", "family_id"),
        Index("ix_hc_member", "family_member_id"),
        Index("ix_hc_type", "family_id", "custodian_type"),
        Index("ix_hc_branch", "branch_id"),
    )


class DuplicateFlag(Base):
    __tablename__ = "duplicate_flags"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    primary_content_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    duplicate_content_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    primary_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    duplicate_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    similarity_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open")
    flagged_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    resolved_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    flagger = relationship("FamilyMember", foreign_keys=[flagged_by])
    resolver = relationship("FamilyMember", foreign_keys=[resolved_by])

    __table_args__ = (
        Index("ix_df_family", "family_id"),
        Index("ix_df_type", "family_id", "content_type"),
        Index("ix_df_status", "family_id", "status"),
        Index("ix_df_primary", "family_id", "content_type", "primary_content_id"),
    )


class FamilyConstitution(Base):
    __tablename__ = "family_constitutions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    family_values: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    family_mission: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    family_vision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    guiding_principles: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    important_traditions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    community_expectations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    creator = relationship("FamilyMember", foreign_keys=[created_by])
    updater = relationship("FamilyMember", foreign_keys=[updated_by])

    __table_args__ = (
        Index("ix_fc_family", "family_id"),
    )


class CouncilMember(Base):
    __tablename__ = "council_members"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    family_member_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False
    )
    council_role: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    appointed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    family_member = relationship("FamilyMember", foreign_keys=[family_member_id])

    __table_args__ = (
        Index("ix_cm_family", "family_id"),
        Index("ix_cm_member", "family_member_id"),
        Index("ix_cm_role", "family_id", "council_role"),
    )


class CouncilMeeting(Base):
    __tablename__ = "council_meetings"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    meeting_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decisions: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    creator = relationship("FamilyMember", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_cmtg_family", "family_id"),
        Index("ix_cmtg_date", "family_id", "meeting_date"),
    )


class CouncilDecision(Base):
    __tablename__ = "council_decisions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    meeting_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("council_meetings.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decision_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    implemented: Mapped[bool] = mapped_column(Boolean, default=False)
    implemented_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    meeting = relationship("CouncilMeeting", foreign_keys=[meeting_id])
    creator = relationship("FamilyMember", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_cd_family", "family_id"),
        Index("ix_cd_meeting", "meeting_id"),
        Index("ix_cd_implemented", "family_id", "implemented"),
    )


class PreservationTask(Base):
    __tablename__ = "preservation_tasks"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    task_type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    assigned_to_role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open")
    priority: Mapped[str] = mapped_column(String(20), default="medium")
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    content_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    content_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True)

    family = relationship("Family", foreign_keys=[family_id])
    assignee = relationship("FamilyMember", foreign_keys=[assigned_to])
    creator = relationship("FamilyMember", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_pt_family", "family_id"),
        Index("ix_pt_status", "family_id", "status"),
        Index("ix_pt_type", "family_id", "task_type"),
        Index("ix_pt_assignee", "assigned_to"),
    )


class SuccessionPlan(Base):
    __tablename__ = "succession_plans"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    role_type: Mapped[str] = mapped_column(String(50), nullable=False)
    current_holder_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    successor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True
    )
    branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("family_branches.id", ondelete="CASCADE"), nullable=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    effective_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])
    current_holder = relationship("FamilyMember", foreign_keys=[current_holder_id])
    successor = relationship("FamilyMember", foreign_keys=[successor_id])

    __table_args__ = (
        Index("ix_sp_family", "family_id"),
        Index("ix_sp_role", "family_id", "role_type"),
        Index("ix_sp_branch", "branch_id"),
    )


class DataQualityAlert(Base):
    __tablename__ = "data_quality_alerts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="medium")
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    content_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    family = relationship("Family", foreign_keys=[family_id])

    __table_args__ = (
        Index("ix_dqa_family", "family_id"),
        Index("ix_dqa_alert_type", "family_id", "alert_type"),
        Index("ix_dqa_resolved", "family_id", "resolved"),
        Index("ix_dqa_severity", "family_id", "severity"),
    )
