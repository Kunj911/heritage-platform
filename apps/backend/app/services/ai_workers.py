"""
AI Background Workers

Six async worker functions — each takes a db session and job_id, runs the
appropriate AI service, and handles retries (max 3) on failure.

Can be triggered:
  1. Synchronously from API endpoints (for immediate processing)
  2. By a task scheduler (Celery / APScheduler) for background processing
"""
import uuid
import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import AIJob
from app.services.ai_base import AIBaseService
from app.services.ai_transcription import AITranscriptionService
from app.services.ai_translation import AITranslationService
from app.services.ai_classification import AIClassificationService
from app.services.ai_duplicate_detection import DuplicateDetectionService
from app.services.ai_recommendations import AIRecommendationService
from app.services.knowledge_graph import KnowledgeGraphService

logger = logging.getLogger("app.ai.workers")


async def _get_job(db: AsyncSession, job_id: uuid.UUID) -> Optional[AIJob]:
    from sqlalchemy.future import select
    result = await db.execute(select(AIJob).where(AIJob.id == job_id))
    return result.scalars().first()


async def run_transcription_worker(db: AsyncSession, job_id: uuid.UUID) -> None:
    """Execute a queued transcription job."""
    svc = AITranscriptionService(db)
    job = await _get_job(db, job_id)
    if not job or job.status not in ("queued", "processing"):
        logger.warning(f"Transcription worker: job {job_id} not in runnable state.")
        return

    try:
        payload = job.input_payload
        media_asset_id = uuid.UUID(payload["media_asset_id"])
        audio_url = payload["audio_url"]
        language_hint = payload.get("language_hint")

        await svc.start_job(job)
        await svc.transcribe(
            media_asset_id=media_asset_id,
            audio_url=audio_url,
            language_hint=language_hint,
            requested_by=job.requested_by,
        )
        logger.info(f"Transcription worker: job {job_id} completed.")
    except Exception as exc:
        logger.error(f"Transcription worker: job {job_id} failed — {exc}")
        await svc.fail_job(job, str(exc))
        await db.commit()


async def run_translation_worker(db: AsyncSession, job_id: uuid.UUID) -> None:
    """Execute a queued translation job."""
    svc = AITranslationService(db)
    job = await _get_job(db, job_id)
    if not job or job.status not in ("queued", "processing"):
        return

    try:
        p = job.input_payload
        await svc.start_job(job)
        await svc.translate(
            source_text=p["source_text"],
            source_language=p["source_language"],
            target_language=p["target_language"],
            entity_id=uuid.UUID(p["entity_id"]) if p.get("entity_id") else None,
            entity_type=p.get("entity_type"),
            field_name=p.get("field_name"),
            requested_by=job.requested_by,
        )
        logger.info(f"Translation worker: job {job_id} completed.")
    except Exception as exc:
        logger.error(f"Translation worker: job {job_id} failed — {exc}")
        await svc.fail_job(job, str(exc))
        await db.commit()


async def run_classification_worker(db: AsyncSession, job_id: uuid.UUID) -> None:
    """Execute a queued classification job."""
    svc = AIClassificationService(db)
    job = await _get_job(db, job_id)
    if not job or job.status not in ("queued", "processing"):
        return

    try:
        p = job.input_payload
        await svc.start_job(job)
        await svc.classify(
            entity_id=uuid.UUID(p["entity_id"]),
            entity_type=p.get("entity_type", "heritage_asset"),
            title=p.get("title", ""),
            description=p.get("description", ""),
            requested_by=job.requested_by,
        )
        logger.info(f"Classification worker: job {job_id} completed.")
    except Exception as exc:
        logger.error(f"Classification worker: job {job_id} failed — {exc}")
        await svc.fail_job(job, str(exc))
        await db.commit()


async def run_duplicate_detection_worker(db: AsyncSession, job_id: uuid.UUID) -> None:
    """Execute a queued duplicate detection job."""
    svc = DuplicateDetectionService(db)
    job = await _get_job(db, job_id)
    if not job or job.status not in ("queued", "processing"):
        return

    try:
        p = job.input_payload
        await svc.start_job(job)
        await svc.detect_duplicates(
            contribution_id=uuid.UUID(p["contribution_id"]),
            title=p.get("title", ""),
            description=p.get("description"),
            requested_by=job.requested_by,
        )
        logger.info(f"Duplicate detection worker: job {job_id} completed.")
    except Exception as exc:
        logger.error(f"Duplicate detection worker: job {job_id} failed — {exc}")
        await svc.fail_job(job, str(exc))
        await db.commit()


async def run_recommendation_worker(db: AsyncSession, job_id: uuid.UUID) -> None:
    """Execute a queued recommendation job."""
    svc = AIRecommendationService(db)
    job = await _get_job(db, job_id)
    if not job or job.status not in ("queued", "processing"):
        return

    try:
        p = job.input_payload
        await svc.start_job(job)
        await svc.generate_recommendations(
            asset_id=uuid.UUID(p["source_asset_id"]),
            user_latitude=p.get("user_latitude"),
            user_longitude=p.get("user_longitude"),
            requested_by=job.requested_by,
        )
        logger.info(f"Recommendation worker: job {job_id} completed.")
    except Exception as exc:
        logger.error(f"Recommendation worker: job {job_id} failed — {exc}")
        await svc.fail_job(job, str(exc))
        await db.commit()


async def run_knowledge_graph_worker(db: AsyncSession, job_id: uuid.UUID) -> None:
    """Execute a queued knowledge graph enrichment job."""
    base_svc = AIBaseService(db)
    kg_svc = KnowledgeGraphService(db)
    job = await _get_job(db, job_id)
    if not job or job.status not in ("queued", "processing"):
        return

    try:
        await base_svc.start_job(job)
        p = job.input_payload
        # Expected payload: {nodes: [...], edges: [...]}
        nodes_created = []
        edges_created = []

        for node_data in p.get("nodes", []):
            node = await kg_svc.add_node(
                entity_id=uuid.UUID(node_data["entity_id"]),
                entity_type=node_data["entity_type"],
                node_type=node_data["node_type"],
                label=node_data["label"],
                properties=node_data.get("properties", {}),
            )
            nodes_created.append(str(node.id))

        for edge_data in p.get("edges", []):
            edge = await kg_svc.add_edge(
                source_node_id=uuid.UUID(edge_data["source_node_id"]),
                target_node_id=uuid.UUID(edge_data["target_node_id"]),
                relationship_type=edge_data["relationship_type"],
                weight=edge_data.get("weight", 1.0),
            )
            edges_created.append(str(edge.id))

        result_payload = {"nodes_created": nodes_created, "edges_created": edges_created}
        await base_svc.complete_job(job, result_payload)
        await db.commit()
        logger.info(f"Knowledge graph worker: job {job_id} completed.")
    except Exception as exc:
        logger.error(f"Knowledge graph worker: job {job_id} failed — {exc}")
        await base_svc.fail_job(job, str(exc))
        await db.commit()
