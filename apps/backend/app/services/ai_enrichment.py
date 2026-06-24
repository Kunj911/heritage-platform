"""
AI Semantic Enrichment Service

Generates secondary metadata stored SEPARATELY from published content:
  - Suggested tags
  - Suggested categories
  - Related historical events
  - Suggested connections to other assets

All enrichment results land in review_pending.
Nothing is applied to published content without explicit approval.
"""
import uuid
import hashlib
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai_base import AIBaseService

_COMMON_HERITAGE_TAGS = [
    "architecture", "history", "culture", "religion", "art",
    "tradition", "festival", "monument", "manuscript", "textile",
    "music", "dance", "cuisine", "craft", "landscape",
]

_HISTORICAL_EVENTS_MAP = {
    "fort": ["Battle of Panipat 1526", "Mughal Expansion 1556", "Maratha Confederacy 1674"],
    "temple": ["Chola Dynasty 850–1279", "Vijayanagara Empire 1336–1646"],
    "festival": ["Colonial Documentation 1857", "Independence Movement 1947"],
    "textile": ["Silk Road Trade Route 200 BCE", "East India Company Trade 1600s"],
    "manuscript": ["Nalanda University 5th century CE", "Islamic Golden Age 800–1258"],
}


def _mock_enrich(title: str, description: str) -> dict[str, Any]:
    """Keyword-driven mock enrichment."""
    text = (title + " " + description).lower()
    h = int(hashlib.md5(title.encode()).hexdigest()[:6], 16)

    # Pick 3–5 tags based on hash
    n_tags = 3 + (h % 3)
    offset = h % len(_COMMON_HERITAGE_TAGS)
    suggested_tags = _COMMON_HERITAGE_TAGS[offset:offset + n_tags]

    # Match related events
    related_events: list[str] = []
    for kw, events in _HISTORICAL_EVENTS_MAP.items():
        if kw in text:
            related_events.extend(events[:2])
    if not related_events:
        related_events = ["Indian Heritage Documentation Project 1950"]

    suggested_connections: list[str] = []

    return {
        "suggested_tags": suggested_tags,
        "suggested_categories": [suggested_tags[0]] if suggested_tags else ["architecture"],
        "related_historical_events": related_events[:3],
        "suggested_connections": suggested_connections,
        "enrichment_confidence": round(0.72 + (h % 22) / 100.0, 3),
    }


class AIEnrichmentService(AIBaseService):

    async def enrich(
        self,
        entity_id: uuid.UUID,
        entity_type: str = "heritage_asset",
        title: str = "",
        description: str = "",
        requested_by: Optional[uuid.UUID] = None,
    ) -> dict[str, Any]:

        input_payload = {
            "entity_id": str(entity_id),
            "entity_type": entity_type,
            "title": title,
        }

        job = await self.create_job(
            job_type="enrichment",
            input_payload=input_payload,
            entity_id=entity_id,
            entity_type=entity_type,
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            if self.mock_mode:
                pred = _mock_enrich(title, description)
            else:
                pred = _mock_enrich(title, description)  # Production: swap with embedding call

            await self.save_result(
                job, "enrichment", pred, pred["enrichment_confidence"]
            )
            await self.complete_job(job, pred)
            await self.db.flush()
            await self.db.commit()
            return {"job_id": str(job.id), **pred}

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise
