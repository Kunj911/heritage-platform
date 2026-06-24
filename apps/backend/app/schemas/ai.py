"""
AI Layer — Pydantic v2 Schemas

All AI responses carry review_status. The AIReviewRequest is the single
entrypoint for HITL approve / reject / edit workflows.
"""
from __future__ import annotations
import uuid
from datetime import datetime
from typing import Any, Optional, List, Literal
from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Shared
# ---------------------------------------------------------------------------

class AIJobResponse(BaseModel):
    id: uuid.UUID
    job_type: str
    status: str
    entity_id: Optional[uuid.UUID]
    entity_type: Optional[str]
    retry_count: int
    duration_ms: Optional[int]
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class AIResultResponse(BaseModel):
    id: uuid.UUID
    job_id: uuid.UUID
    result_type: str
    confidence_score: Optional[float]
    review_status: str
    reviewed_by: Optional[uuid.UUID]
    reviewer_notes: Optional[str]
    reviewed_at: Optional[datetime]
    version: int
    is_latest: bool
    result_payload: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class AIReviewRequest(BaseModel):
    """Used to approve, reject, or edit any AI result."""
    action: Literal["approve", "reject", "edit"]
    reviewer_notes: Optional[str] = None
    edited_payload: Optional[dict[str, Any]] = None  # For 'edit' action


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

class ClassificationRequest(BaseModel):
    entity_id: uuid.UUID
    entity_type: str = "heritage_asset"
    title: Optional[str] = None
    description: Optional[str] = None
    location_name: Optional[str] = None
    extra_context: Optional[dict[str, Any]] = None


class ClassificationResponse(BaseModel):
    job_id: uuid.UUID
    classification_id: uuid.UUID
    predicted_heritage_type: Optional[str]
    predicted_era: Optional[str]
    predicted_category: Optional[str]
    predicted_region: Optional[str]
    predicted_language: Optional[str]
    predicted_preservation_status: Optional[str]
    confidence_score: float
    confidence_breakdown: dict[str, Any]
    suggested_tags: List[str]
    review_status: str
    human_review_required: bool = True

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Duplicate Detection
# ---------------------------------------------------------------------------

class DuplicateMatch(BaseModel):
    asset_id: uuid.UUID
    title: str
    similarity_score: float
    similarity_type: str  # text | metadata | title | description


class DuplicateDetectionRequest(BaseModel):
    contribution_id: uuid.UUID
    title: str
    description: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class DuplicateDetectionResponse(BaseModel):
    job_id: uuid.UUID
    contribution_id: uuid.UUID
    has_duplicates: bool
    threshold: float = 0.88
    matches: List[DuplicateMatch]
    review_status: str
    human_review_required: bool = True


# ---------------------------------------------------------------------------
# Transcription
# ---------------------------------------------------------------------------

class TranscriptionSegment(BaseModel):
    start: float
    end: float
    text: str
    speaker: Optional[str] = None


class TranscriptionRequest(BaseModel):
    media_asset_id: uuid.UUID
    audio_url: str
    language_hint: Optional[str] = None


class TranscriptionResponse(BaseModel):
    job_id: uuid.UUID
    transcription_id: uuid.UUID
    transcription_text: str
    segments: List[TranscriptionSegment]
    language_detected: Optional[str]
    confidence_score: float
    duration_seconds: Optional[float]
    word_count: Optional[int]
    speaker_count: Optional[int]
    review_status: str
    human_review_required: bool = True

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Translation
# ---------------------------------------------------------------------------

SUPPORTED_LANGUAGES = ["en", "hi", "gu", "ta", "mr", "bn"]


class TranslationRequest(BaseModel):
    source_text: str = Field(..., min_length=1)
    source_language: str
    target_language: str
    entity_id: Optional[uuid.UUID] = None
    entity_type: Optional[str] = None
    field_name: Optional[str] = None

    @field_validator("source_language", "target_language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        if v not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Language '{v}' not supported. Supported: {SUPPORTED_LANGUAGES}")
        return v


class TranslationResponse(BaseModel):
    job_id: uuid.UUID
    translation_id: uuid.UUID
    source_language: str
    target_language: str
    source_text: str
    translated_text: str
    confidence_score: float
    low_confidence_flagged: bool
    review_status: str
    human_review_required: bool = True

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Moderation
# ---------------------------------------------------------------------------

class ModerationFlags(BaseModel):
    spam: bool = False
    toxic: bool = False
    low_quality: bool = False
    copyright: bool = False
    suspicious: bool = False


class ModerationResultResponse(BaseModel):
    job_id: uuid.UUID
    moderation_id: uuid.UUID
    contribution_id: Optional[uuid.UUID]
    risk_score: float
    quarantined: bool
    flags: ModerationFlags
    reasoning: Optional[str]
    suggested_action: Optional[str]
    review_status: str
    human_review_required: bool = True

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------

class RecommendationItem(BaseModel):
    asset_id: uuid.UUID
    title: str
    score: float
    geo_score: float
    affinity_score: float
    era_score: float
    distance_km: Optional[float] = None
    reason: str


class RecommendationResponse(BaseModel):
    job_id: Optional[uuid.UUID]
    source_asset_id: uuid.UUID
    recommendations: List[RecommendationItem]
    total: int


# ---------------------------------------------------------------------------
# Knowledge Graph
# ---------------------------------------------------------------------------

class KnowledgeGraphNodeCreate(BaseModel):
    node_type: str
    entity_id: uuid.UUID
    entity_type: str
    label: str
    properties: Optional[dict[str, Any]] = None


class KnowledgeGraphEdgeCreate(BaseModel):
    source_node_id: uuid.UUID
    target_node_id: uuid.UUID
    relationship_type: str
    weight: float = Field(default=1.0, ge=0.0, le=1.0)
    properties: Optional[dict[str, Any]] = None


class KnowledgeGraphNodeResponse(BaseModel):
    id: uuid.UUID
    node_type: str
    entity_id: uuid.UUID
    entity_type: str
    label: str
    properties: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class KnowledgeGraphEdgeResponse(BaseModel):
    id: uuid.UUID
    source_node_id: uuid.UUID
    target_node_id: uuid.UUID
    relationship_type: str
    weight: float
    properties: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class KnowledgeGraphNeighboursResponse(BaseModel):
    node: KnowledgeGraphNodeResponse
    edges: List[KnowledgeGraphEdgeResponse]
    neighbours: List[KnowledgeGraphNodeResponse]
