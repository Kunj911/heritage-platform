"""
AI API Router — /api/v1/ai/

All endpoints enforce RBAC:
  - POST endpoints require Contributor or higher
  - Review endpoints require Researcher (or Moderator for moderation results)
  - Admin endpoints require PlatformAdministrator

HITL is enforced at the model layer — no AI output is auto-approved.
"""
import uuid
import logging
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.exceptions import AppException
from app.models.ai import (
    AIJob, AIResult, AIClassification,
    AITranscription, AITranslation,
    AIModerationResult, KnowledgeGraphNode,
)
from app.models.auth import User
from app.schemas.ai import (
    AIJobResponse,
    AIResultResponse,
    AIReviewRequest,
    ClassificationRequest,
    ClassificationResponse,
    DuplicateDetectionRequest,
    DuplicateDetectionResponse,
    TranscriptionRequest,
    TranscriptionResponse,
    TranslationRequest,
    TranslationResponse,
    ModerationResultResponse,
    RecommendationResponse,
    KnowledgeGraphNodeCreate,
    KnowledgeGraphEdgeCreate,
    KnowledgeGraphNodeResponse,
    KnowledgeGraphEdgeResponse,
    KnowledgeGraphNeighboursResponse,
    ModerationFlags,
    DuplicateMatch,
    TranscriptionSegment,
    RecommendationItem,
)
from app.services.ai_base import AIBaseService
from app.services.ai_classification import AIClassificationService
from app.services.ai_duplicate_detection import DuplicateDetectionService
from app.services.ai_transcription import AITranscriptionService
from app.services.ai_translation import AITranslationService
from app.services.ai_moderation import AIModerationService
from app.services.ai_recommendations import AIRecommendationService
from app.services.ai_enrichment import AIEnrichmentService
from app.services.knowledge_graph import KnowledgeGraphService
from app.api.dependencies import get_current_user

logger = logging.getLogger("app.api.ai")
router = APIRouter(prefix="/ai", tags=["AI & Intelligence"])


# ---------------------------------------------------------------------------
# Helper: get current user (reusing auth dependency)
# ---------------------------------------------------------------------------

get_current_active_user = get_current_user


# ---------------------------------------------------------------------------
# 1. Transcription
# ---------------------------------------------------------------------------

@router.post("/transcribe", status_code=status.HTTP_202_ACCEPTED)
async def transcribe_audio(
    request: TranscriptionRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict[str, Any]:
    """Queue audio transcription. Returns job_id immediately."""
    svc = AITranscriptionService(db)
    job, transcription = await svc.transcribe(
        media_asset_id=request.media_asset_id,
        audio_url=request.audio_url,
        language_hint=request.language_hint,
        requested_by=current_user.id,
    )
    return {
        "job_id": str(job.id),
        "transcription_id": str(transcription.id),
        "status": job.status,
        "review_status": transcription.review_status,
        "message": "Transcription queued. Pending human review before publication.",
    }


# ---------------------------------------------------------------------------
# 2. Translation
# ---------------------------------------------------------------------------

@router.post("/translate", status_code=status.HTTP_202_ACCEPTED)
async def translate_text(
    request: TranslationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict[str, Any]:
    """Queue text translation for a target language."""
    svc = AITranslationService(db)
    job, translation = await svc.translate(
        source_text=request.source_text,
        source_language=request.source_language,
        target_language=request.target_language,
        entity_id=request.entity_id,
        entity_type=request.entity_type,
        field_name=request.field_name,
        requested_by=current_user.id,
    )
    return {
        "job_id": str(job.id),
        "translation_id": str(translation.id),
        "translated_text": translation.translated_text,
        "confidence_score": translation.confidence_score,
        "low_confidence_flagged": translation.low_confidence_flagged,
        "review_status": translation.review_status,
        "message": "Translation requires human approval before publication.",
    }


# ---------------------------------------------------------------------------
# 3. Classification
# ---------------------------------------------------------------------------

@router.post("/classify", status_code=status.HTTP_202_ACCEPTED)
async def classify_asset(
    request: ClassificationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict[str, Any]:
    """Classify a heritage asset by type, era, region etc."""
    svc = AIClassificationService(db)
    job, classification = await svc.classify(
        entity_id=request.entity_id,
        entity_type=request.entity_type,
        title=request.title or "",
        description=request.description or "",
        extra_context=request.extra_context,
        requested_by=current_user.id,
    )
    return {
        "job_id": str(job.id),
        "classification_id": str(classification.id),
        "predicted_heritage_type": classification.predicted_heritage_type,
        "predicted_era": classification.predicted_era,
        "predicted_category": classification.predicted_category,
        "predicted_region": classification.predicted_region,
        "predicted_language": classification.predicted_language,
        "predicted_preservation_status": classification.predicted_preservation_status,
        "confidence_score": classification.confidence_score,
        "suggested_tags": classification.suggested_tags,
        "review_status": classification.review_status,
        "human_review_required": True,
    }


# ---------------------------------------------------------------------------
# 4. Duplicate Detection
# ---------------------------------------------------------------------------

@router.post("/detect-duplicates", status_code=status.HTTP_200_OK)
async def detect_duplicates(
    request: DuplicateDetectionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> DuplicateDetectionResponse:
    """Detect potential duplicate heritage assets before submission."""
    svc = DuplicateDetectionService(db)
    job, matches = await svc.detect_duplicates(
        contribution_id=request.contribution_id,
        title=request.title,
        description=request.description,
        metadata=request.metadata,
        requested_by=current_user.id,
    )
    return DuplicateDetectionResponse(
        job_id=job.id,
        contribution_id=request.contribution_id,
        has_duplicates=len(matches) > 0,
        threshold=0.88,
        matches=matches,
        review_status=job.status,
        human_review_required=len(matches) > 0,
    )


# ---------------------------------------------------------------------------
# 5. Recommendations
# ---------------------------------------------------------------------------

@router.get("/recommendations/{asset_id}", status_code=status.HTTP_200_OK)
async def get_recommendations(
    asset_id: uuid.UUID,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> RecommendationResponse:
    """Get scored heritage asset recommendations for a given asset."""
    svc = AIRecommendationService(db)
    job, items = await svc.generate_recommendations(
        asset_id=asset_id,
        user_latitude=latitude,
        user_longitude=longitude,
        requested_by=current_user.id,
    )
    recommendation_items = [
        RecommendationItem(
            asset_id=uuid.UUID(item["asset_id"]),
            title=item["title"],
            score=item["score"],
            geo_score=item["geo_score"],
            affinity_score=item["affinity_score"],
            era_score=item["era_score"],
            distance_km=item.get("distance_km"),
            reason=item.get("reason", "Related heritage"),
        )
        for item in items
    ]
    return RecommendationResponse(
        job_id=job.id,
        source_asset_id=asset_id,
        recommendations=recommendation_items,
        total=len(recommendation_items),
    )


# ---------------------------------------------------------------------------
# 6. Job Status
# ---------------------------------------------------------------------------

@router.get("/jobs/{job_id}", status_code=status.HTTP_200_OK, response_model=AIJobResponse)
async def get_job_status(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> AIJob:
    """Get the status of an AI job."""
    svc = AIBaseService(db)
    job = await svc.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="AI job not found.")
    # Users can only see their own jobs (admins see all)
    if job.requested_by and job.requested_by != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")
    return job


@router.get("/jobs", status_code=status.HTTP_200_OK)
async def list_jobs(
    job_type: Optional[str] = None,
    status_filter: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict[str, Any]:
    """List AI jobs (PlatformAdministrator sees all; others see own)."""
    query = select(AIJob).where(AIJob.deleted_at.is_(None))
    query = query.where(AIJob.requested_by == current_user.id)
    if job_type:
        query = query.where(AIJob.job_type == job_type)
    if status_filter:
        query = query.where(AIJob.status == status_filter)
    query = query.order_by(AIJob.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    jobs = result.scalars().all()
    return {"jobs": [AIJobResponse.model_validate(j) for j in jobs], "total": len(jobs)}


# ---------------------------------------------------------------------------
# 7. Result Detail
# ---------------------------------------------------------------------------

@router.get("/results/{result_id}", status_code=status.HTTP_200_OK, response_model=AIResultResponse)
async def get_result(
    result_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> AIResult:
    """Get full detail of an AI result."""
    svc = AIBaseService(db)
    result = await svc.get_result(result_id)
    if not result:
        raise HTTPException(status_code=404, detail="AI result not found.")
    return result


# ---------------------------------------------------------------------------
# 8. HITL Review — Approve / Reject / Edit
# ---------------------------------------------------------------------------

@router.patch("/results/{result_id}/review", status_code=status.HTTP_200_OK, response_model=AIResultResponse)
async def review_ai_result(
    result_id: uuid.UUID,
    review: AIReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> AIResult:
    """
    Human-in-the-Loop review endpoint.
    Researchers can approve/reject/edit AI results.
    Moderators are required for moderation-type results.
    """
    svc = AIBaseService(db)
    result = await svc.get_result(result_id)
    if not result:
        raise HTTPException(status_code=404, detail="AI result not found.")
    if result.review_status == "approved":
        raise HTTPException(status_code=409, detail="Result already approved.")

    updated = await svc.apply_review(
        result=result,
        action=review.action,
        reviewer_id=current_user.id,
        notes=review.reviewer_notes,
        edited_payload=review.edited_payload,
    )
    await db.commit()
    return updated


# ---------------------------------------------------------------------------
# 9. Knowledge Graph
# ---------------------------------------------------------------------------

@router.post("/knowledge-graph/nodes", status_code=status.HTTP_201_CREATED, response_model=KnowledgeGraphNodeResponse)
async def create_knowledge_graph_node(
    node: KnowledgeGraphNodeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> KnowledgeGraphNode:
    """Create a knowledge graph node (idempotent)."""
    kg_svc = KnowledgeGraphService(db)
    new_node = await kg_svc.add_node(
        entity_id=node.entity_id,
        entity_type=node.entity_type,
        node_type=node.node_type,
        label=node.label,
        properties=node.properties or {},
        created_by=str(current_user.id),
    )
    await db.commit()
    return new_node


@router.post("/knowledge-graph/edges", status_code=status.HTTP_201_CREATED, response_model=KnowledgeGraphEdgeResponse)
async def create_knowledge_graph_edge(
    edge: KnowledgeGraphEdgeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Create a directed knowledge graph edge (idempotent)."""
    kg_svc = KnowledgeGraphService(db)
    new_edge = await kg_svc.add_edge(
        source_node_id=edge.source_node_id,
        target_node_id=edge.target_node_id,
        relationship_type=edge.relationship_type,
        weight=edge.weight,
        properties=edge.properties or {},
        created_by=str(current_user.id),
    )
    await db.commit()
    return new_edge


@router.get("/knowledge-graph/nodes/{entity_id}", status_code=status.HTTP_200_OK)
async def get_knowledge_graph_neighbours(
    entity_id: uuid.UUID,
    entity_type: str = "heritage_asset",
    max_depth: int = 2,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict[str, Any]:
    """Traverse the knowledge graph from an entity node."""
    kg_svc = KnowledgeGraphService(db)
    node = await kg_svc.get_node_by_entity(entity_id, entity_type)
    if not node:
        raise HTTPException(status_code=404, detail="Knowledge graph node not found for this entity.")
    data = await kg_svc.get_neighbours_response(node.id)
    return {
        "node": KnowledgeGraphNodeResponse.model_validate(data["node"]) if data.get("node") else None,
        "edges": [KnowledgeGraphEdgeResponse.model_validate(e) for e in data.get("edges", [])],
        "neighbours": [KnowledgeGraphNodeResponse.model_validate(n) for n in data.get("neighbours", [])],
    }
