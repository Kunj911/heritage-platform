"""
AI Base Service — Job lifecycle management + mock-mode dispatcher.

All AI services inherit from AIBaseService to get:
  - create_job()     : Insert ai_jobs row, return job_id
  - start_job()      : Transition to processing
  - complete_job()   : Set completed + duration_ms
  - fail_job()       : Set failed + error_message, handle retries
  - save_result()    : Persist result, always land in review_pending
"""
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.ai import AIJob, AIResult


def is_mock_mode() -> bool:
    """Read AI_MOCK_MODE env flag. Defaults to True for local/test safety."""
    return os.getenv("AI_MOCK_MODE", "true").lower() in ("true", "1", "yes")


class AIBaseService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.mock_mode = is_mock_mode()

    # ------------------------------------------------------------------
    # Job Lifecycle
    # ------------------------------------------------------------------

    async def create_job(
        self,
        job_type: str,
        input_payload: dict[str, Any],
        entity_id: Optional[uuid.UUID] = None,
        entity_type: Optional[str] = None,
        requested_by: Optional[uuid.UUID] = None,
    ) -> AIJob:
        job = AIJob(
            id=uuid.uuid4(),
            job_type=job_type,
            status="queued",
            requested_by=requested_by,
            entity_id=entity_id,
            entity_type=entity_type,
            input_payload=input_payload,
        )
        self.db.add(job)
        await self.db.flush()
        return job

    async def start_job(self, job: AIJob) -> None:
        job.status = "processing"
        job.started_at = datetime.now(timezone.utc)
        await self.db.flush()

    async def complete_job(self, job: AIJob, output_payload: dict[str, Any]) -> None:
        job.status = "completed"
        job.output_payload = output_payload
        job.completed_at = datetime.now(timezone.utc)
        if job.started_at:
            delta = job.completed_at - job.started_at
            job.duration_ms = int(delta.total_seconds() * 1000)
        await self.db.flush()

    async def fail_job(self, job: AIJob, error: str) -> None:
        job.retry_count += 1
        job.error_message = error
        if job.retry_count >= job.max_retries:
            job.status = "failed"
        else:
            job.status = "queued"  # Re-queue for retry
        await self.db.flush()

    # ------------------------------------------------------------------
    # Result Persistence
    # ------------------------------------------------------------------

    async def save_result(
        self,
        job: AIJob,
        result_type: str,
        result_payload: dict[str, Any],
        confidence_score: Optional[float] = None,
    ) -> AIResult:
        """Save AI output. Always lands in review_pending — HITL enforced."""
        result = AIResult(
            id=uuid.uuid4(),
            job_id=job.id,
            result_type=result_type,
            confidence_score=confidence_score,
            review_status="review_pending",
            result_payload=result_payload,
        )
        self.db.add(result)
        # Set job to review_pending too
        job.status = "review_pending"
        await self.db.flush()
        return result

    async def get_job(self, job_id: uuid.UUID) -> Optional[AIJob]:
        result = await self.db.execute(select(AIJob).where(AIJob.id == job_id))
        return result.scalars().first()

    async def get_result(self, result_id: uuid.UUID) -> Optional[AIResult]:
        result = await self.db.execute(select(AIResult).where(AIResult.id == result_id))
        return result.scalars().first()

    async def apply_review(
        self,
        result: AIResult,
        action: str,
        reviewer_id: uuid.UUID,
        notes: Optional[str] = None,
        edited_payload: Optional[dict[str, Any]] = None,
    ) -> AIResult:
        """Apply approve / reject / edit decision. Updates both result and job."""
        result.reviewed_by = reviewer_id
        result.reviewer_notes = notes
        result.reviewed_at = datetime.now(timezone.utc)

        if action == "approve":
            result.review_status = "approved"
            result.job.status = "approved"
        elif action == "reject":
            result.review_status = "rejected"
            result.job.status = "rejected"
        elif action == "edit":
            if edited_payload:
                # Create new version, mark old as not latest
                result.is_latest = False
                new_result = AIResult(
                    id=uuid.uuid4(),
                    job_id=result.job_id,
                    result_type=result.result_type,
                    confidence_score=result.confidence_score,
                    review_status="approved",
                    reviewed_by=reviewer_id,
                    reviewer_notes=notes,
                    reviewed_at=datetime.now(timezone.utc),
                    version=result.version + 1,
                    is_latest=True,
                    result_payload=edited_payload,
                )
                self.db.add(new_result)
                result.job.status = "approved"
                await self.db.flush()
                return new_result

        await self.db.flush()
        return result
