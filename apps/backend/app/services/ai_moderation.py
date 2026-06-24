"""
AI Moderation Service

Analyzes contributions for:
  - Spam           (repetitive, solicitation, unrelated content)
  - Toxic content  (hate speech, political bias, inappropriate terms)
  - Low quality    (very short, incoherent, no heritage relevance)
  - Copyright risk (known copyrighted phrases, watermark patterns)
  - Suspicious     (unusual submission patterns, duplicate accounts)

Risk Score [0.0 – 1.0]:
  > 0.75 → Quarantine immediately, route to Moderator dashboard.
  0.5 – 0.75 → Flag for review, allow submission.
  < 0.5 → Low risk, standard processing.

HITL: Moderators must approve/reject all results before any action is taken.
"""
import uuid
import re
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import AIJob, AIModerationResult
from app.services.ai_base import AIBaseService

QUARANTINE_THRESHOLD = 0.75

# Simple keyword sets for mock moderation
_SPAM_PATTERNS = {
    "buy now", "click here", "free offer", "win prize", "lottery", "discount"
}
_TOXIC_PATTERNS = {
    "hate", "violence", "kill", "racist", "terror", "extremist"
}
_LOW_QUALITY_MIN_WORDS = 10


def _mock_moderate(text: str) -> dict[str, Any]:
    """Deterministic keyword-based mock moderation."""
    words = text.lower().split()
    word_set = set(words)
    word_count = len(words)

    spam = any(p in text.lower() for p in _SPAM_PATTERNS)
    toxic = any(p in text.lower() for p in _TOXIC_PATTERNS)
    low_quality = word_count < _LOW_QUALITY_MIN_WORDS
    copyright = bool(re.search(r"\(c\)|©|copyright\s+\d{4}", text.lower()))
    suspicious = False

    # Risk scoring
    risk = 0.0
    if toxic:
        risk += 0.50
    if spam:
        risk += 0.30
    if copyright:
        risk += 0.25
    if low_quality:
        risk += 0.10
    if suspicious:
        risk += 0.15

    risk = min(round(risk, 3), 1.0)
    quarantined = risk > QUARANTINE_THRESHOLD

    flags = {
        "spam": spam,
        "toxic": toxic,
        "low_quality": low_quality,
        "copyright": copyright,
        "suspicious": suspicious,
    }

    active_flags = [k for k, v in flags.items() if v]

    if quarantined:
        suggested_action = "quarantine"
        reasoning = f"High risk content detected: {', '.join(active_flags) or 'composite score'}."
    elif risk > 0.5:
        suggested_action = "flag_for_review"
        reasoning = f"Moderate risk flags detected: {', '.join(active_flags) or 'none'}."
    else:
        suggested_action = "approve"
        reasoning = "Content passes moderation checks."

    return {
        "risk_score": risk,
        "quarantined": quarantined,
        "flags": flags,
        "reasoning": reasoning,
        "suggested_action": suggested_action,
    }


class AIModerationService(AIBaseService):

    async def moderate(
        self,
        contribution_id: uuid.UUID,
        text: str,
        requested_by: Optional[uuid.UUID] = None,
    ) -> tuple[AIJob, AIModerationResult]:

        input_payload = {
            "contribution_id": str(contribution_id),
            "text_length": len(text),
        }

        job = await self.create_job(
            job_type="moderation",
            input_payload=input_payload,
            entity_id=contribution_id,
            entity_type="contribution",
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            if self.mock_mode:
                pred = _mock_moderate(text)
            else:
                pred = await self._call_moderation_api(text)

            mod_result = AIModerationResult(
                job_id=job.id,
                contribution_id=contribution_id,
                risk_score=pred["risk_score"],
                quarantined=pred["quarantined"],
                flags=pred["flags"],
                reasoning=pred["reasoning"],
                suggested_action=pred["suggested_action"],
                review_status="review_pending",
            )
            self.db.add(mod_result)

            await self.save_result(job, "moderation", pred, 1.0 - pred["risk_score"])
            await self.complete_job(job, pred)
            await self.db.flush()
            await self.db.commit()
            return job, mod_result

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise

    async def _call_moderation_api(self, text: str) -> dict[str, Any]:
        """Production hook — replace with toxicity/safety classifier API call."""
        return _mock_moderate(text)
