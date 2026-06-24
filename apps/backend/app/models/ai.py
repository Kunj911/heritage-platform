"""
AI & Intelligence Layer — SQLAlchemy Models

All AI-generated results land in review_pending status.
No AI output is published without explicit Researcher/Moderator approval.
"""
import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


# ---------------------------------------------------------------------------
# AI Job Framework
# ---------------------------------------------------------------------------

class AIJob(Base):
    """Generic AI job tracker. Every AI operation creates one row here."""
    __tablename__ = "ai_jobs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    # job_type: transcription | translation | classification | duplicate_detection
    #            | recommendation | knowledge_graph | enrichment | moderation
    job_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    # status: queued | processing | completed | failed | review_pending | approved | rejected
    status: Mapped[str] = mapped_column(String(50), default="queued", nullable=False, index=True)

    # Who triggered the job (nullable for system-triggered)
    requested_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Reference to the entity this job operates on
    entity_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True, index=True)
    entity_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Payload in / out
    input_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    output_payload: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Execution tracking
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_retries: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    timeout_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    requester = relationship("User", foreign_keys=[requested_by])
    results = relationship("AIResult", back_populates="job", cascade="all, delete-orphan")


class AIResult(Base):
    """Generic AI result store. Every job produces one or more results here."""
    __tablename__ = "ai_results"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ai_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # result_type mirrors job_type for direct querying
    result_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Confidence [0.0 – 1.0]
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # HITL review fields
    # review_status: review_pending | approved | rejected
    review_status: Mapped[str] = mapped_column(String(50), default="review_pending", nullable=False, index=True)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Version tracking for edits
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_latest: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Raw result payload
    result_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("AIJob", back_populates="results")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


# ---------------------------------------------------------------------------
# AI Classifications
# ---------------------------------------------------------------------------

class AIClassification(Base):
    """Heritage classification predictions. Linked to a contribution or asset."""
    __tablename__ = "ai_classifications"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ai_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # The entity being classified
    entity_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)

    # Predicted fields
    predicted_heritage_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    predicted_era: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    predicted_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    predicted_region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    predicted_language: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    predicted_preservation_status: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Confidence breakdown per field (JSON)
    confidence_breakdown: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    suggested_tags: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=list)

    # Overall confidence
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    # HITL
    review_status: Mapped[str] = mapped_column(String(50), default="review_pending", nullable=False, index=True)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("AIJob")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


# ---------------------------------------------------------------------------
# AI Recommendations
# ---------------------------------------------------------------------------

class AIRecommendation(Base):
    """Asset-to-asset scored recommendations."""
    __tablename__ = "ai_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ai_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Source asset
    source_asset_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("heritage_assets.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Recommended items (ordered scored list in JSON)
    # [{ "asset_id": "...", "score": 0.92, "geo_score": 0.4, "affinity_score": 0.35, "era_score": 0.17 }]
    recommendations: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=list)

    # Signal weights used
    geo_weight: Mapped[float] = mapped_column(Float, default=0.40)
    affinity_weight: Mapped[float] = mapped_column(Float, default=0.35)
    era_weight: Mapped[float] = mapped_column(Float, default=0.25)

    # Context (optional user location for geo scoring)
    user_latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    user_longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("AIJob")
    source_asset = relationship("HeritageAsset", foreign_keys=[source_asset_id])


# ---------------------------------------------------------------------------
# AI Transcriptions
# ---------------------------------------------------------------------------

class AITranscription(Base):
    """Audio transcription results with timestamped segments."""
    __tablename__ = "ai_transcriptions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ai_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    media_asset_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("media_assets.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Full transcription text
    transcription_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Timestamped segments: [{"start": 0.0, "end": 4.5, "text": "...", "speaker": "1"}]
    segments: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=list)

    # Detected language (ISO 639-1)
    language_detected: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Audio metadata
    duration_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    word_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    speaker_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # HITL
    review_status: Mapped[str] = mapped_column(String(50), default="review_pending", nullable=False, index=True)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Edited transcript (post-review human correction)
    edited_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("AIJob")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


# ---------------------------------------------------------------------------
# AI Translations
# ---------------------------------------------------------------------------

class AITranslation(Base):
    """Translation drafts with confidence scoring and version tracking."""
    __tablename__ = "ai_translations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ai_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Source & target
    source_language: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    target_language: Mapped[str] = mapped_column(String(10), nullable=False, index=True)

    source_text: Mapped[str] = mapped_column(Text, nullable=False)
    translated_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Confidence < 0.90 → flagged for mandatory review
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    low_confidence_flagged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Entity reference
    entity_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True, index=True)
    entity_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    field_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Version tracking
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_latest: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # HITL
    review_status: Mapped[str] = mapped_column(String(50), default="review_pending", nullable=False, index=True)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    edited_translation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("AIJob")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


# ---------------------------------------------------------------------------
# AI Moderation Results
# ---------------------------------------------------------------------------

class AIModerationResult(Base):
    """Moderation risk scores for contributions. Risk > 0.75 → quarantine."""
    __tablename__ = "ai_moderation_results"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("ai_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )

    contribution_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("contributions.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Risk score [0.0 – 1.0]. > 0.75 triggers quarantine.
    risk_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    quarantined: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    # Flags: { "spam": true, "toxic": false, "low_quality": false, "copyright": false, "suspicious": false }
    flags: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    # AI reasoning and suggested action
    reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    suggested_action: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # HITL — Moderator must review
    review_status: Mapped[str] = mapped_column(String(50), default="review_pending", nullable=False, index=True)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    job = relationship("AIJob")
    reviewer = relationship("User", foreign_keys=[reviewed_by])


# ---------------------------------------------------------------------------
# Knowledge Graph
# ---------------------------------------------------------------------------

class KnowledgeGraphNode(Base):
    """
    Knowledge graph nodes represent heritage entities.
    node_type: Asset | Place | Culture | Community | Era | Tradition
    """
    __tablename__ = "knowledge_graph_nodes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # node_type: Asset | Place | Culture | Community | Era | Tradition
    node_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Reference to the actual entity in the platform
    entity_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)

    # Display label
    label: Mapped[str] = mapped_column(String(255), nullable=False)

    # Arbitrary properties (latitude, longitude, era_start, era_end, etc.)
    properties: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Outgoing edges
    outgoing_edges = relationship(
        "KnowledgeGraphEdge",
        foreign_keys="KnowledgeGraphEdge.source_node_id",
        back_populates="source_node",
        cascade="all, delete-orphan"
    )
    incoming_edges = relationship(
        "KnowledgeGraphEdge",
        foreign_keys="KnowledgeGraphEdge.target_node_id",
        back_populates="target_node",
        cascade="all, delete-orphan"
    )


class KnowledgeGraphEdge(Base):
    """
    Directed edges between knowledge graph nodes.
    relationship_type: LocatedIn | AssociatedWith | CustomOf | RelatedTo | PartOf
    """
    __tablename__ = "knowledge_graph_edges"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    source_node_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("knowledge_graph_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_node_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("knowledge_graph_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # relationship_type: LocatedIn | AssociatedWith | CustomOf | RelatedTo | PartOf
    relationship_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Edge weight [0.0 – 1.0] used for recommendation scoring
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    # Arbitrary edge metadata
    properties: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    source_node = relationship("KnowledgeGraphNode", foreign_keys=[source_node_id], back_populates="outgoing_edges")
    target_node = relationship("KnowledgeGraphNode", foreign_keys=[target_node_id], back_populates="incoming_edges")
