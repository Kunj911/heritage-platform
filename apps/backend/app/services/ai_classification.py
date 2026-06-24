"""
AI Classification Service

Classifies heritage assets by:
  - Heritage Type (monument, intangible, artifact, site, landscape)
  - Historical Era (ancient, medieval, colonial, post-independence, contemporary)
  - Category (fort, temple, festival, manuscript, recipe, textile, music, dance...)
  - Region (North India, South India, East India, West India, Northeast India)
  - Language (en, hi, gu, ta, mr, bn, te, kn, ml, or, pa)
  - Preservation Status (excellent, good, fair, poor, critical, destroyed)

In mock mode: deterministic predictions based on title keywords.
HITL: All classifications land in review_pending. Researcher must approve.
"""
import uuid
import hashlib
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import AIJob, AIClassification
from app.services.ai_base import AIBaseService

# ---------------------------------------------------------------------------
# Mock classification logic — keyword-driven for deterministic tests
# ---------------------------------------------------------------------------

_HERITAGE_TYPE_RULES = {
    "fort": "monument", "mahal": "monument", "palace": "monument",
    "temple": "monument", "mosque": "monument", "church": "monument",
    "festival": "intangible", "dance": "intangible", "music": "intangible",
    "recipe": "intangible", "textile": "intangible", "craft": "intangible",
    "manuscript": "artifact", "coin": "artifact", "sculpture": "artifact",
    "lake": "landscape", "forest": "landscape", "river": "landscape",
    "cave": "site", "ruins": "site", "excavation": "site",
}

_ERA_RULES = {
    "ancient": "ancient", "vedic": "ancient", "maurya": "ancient", "gupta": "ancient",
    "medieval": "medieval", "sultanate": "medieval", "mughal": "medieval",
    "colonial": "colonial", "british": "colonial", "portuguese": "colonial",
    "independence": "post-independence", "partition": "post-independence",
    "modern": "contemporary", "recent": "contemporary",
}

_REGION_RULES = {
    "rajasthan": "North India", "delhi": "North India", "punjab": "North India",
    "uttar pradesh": "North India", "kashmir": "North India",
    "tamil": "South India", "kerala": "South India", "karnataka": "South India",
    "andhra": "South India", "telangana": "South India",
    "bengal": "East India", "odisha": "East India", "bihar": "East India",
    "assam": "Northeast India", "manipur": "Northeast India", "nagaland": "Northeast India",
    "gujarat": "West India", "maharashtra": "West India", "goa": "West India",
}


def _mock_classify(title: str, description: str) -> dict[str, Any]:
    """Keyword-based deterministic mock classifier."""
    text = (title + " " + description).lower()
    tokens = set(text.split())

    heritage_type = "monument"
    for kw, ht in _HERITAGE_TYPE_RULES.items():
        if kw in text:
            heritage_type = ht
            break

    era = "medieval"
    for kw, e in _ERA_RULES.items():
        if kw in text:
            era = e
            break

    region = "North India"
    for kw, r in _REGION_RULES.items():
        if kw in text:
            region = r
            break

    # Deterministic confidence based on title hash
    h = int(hashlib.md5(title.encode()).hexdigest()[:8], 16)
    confidence = 0.70 + (h % 25) / 100.0  # 0.70 – 0.94

    return {
        "heritage_type": heritage_type,
        "era": era,
        "category": heritage_type,
        "region": region,
        "language": "en",
        "preservation_status": "good",
        "confidence": round(confidence, 3),
        "confidence_breakdown": {
            "heritage_type": round(confidence + 0.02, 3),
            "era": round(confidence - 0.05, 3),
            "region": round(confidence - 0.03, 3),
            "language": 0.99,
        },
        "suggested_tags": [heritage_type, era, region.lower().replace(" ", "_")],
    }


class AIClassificationService(AIBaseService):

    async def classify(
        self,
        entity_id: uuid.UUID,
        entity_type: str = "heritage_asset",
        title: str = "",
        description: str = "",
        extra_context: Optional[dict[str, Any]] = None,
        requested_by: Optional[uuid.UUID] = None,
    ) -> tuple[AIJob, AIClassification]:

        input_payload = {
            "entity_id": str(entity_id),
            "entity_type": entity_type,
            "title": title,
            "description": description,
        }

        job = await self.create_job(
            job_type="classification",
            input_payload=input_payload,
            entity_id=entity_id,
            entity_type=entity_type,
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            if self.mock_mode:
                pred = _mock_classify(title, description)
            else:
                pred = await self._call_classification_api(title, description)

            classification = AIClassification(
                job_id=job.id,
                entity_id=entity_id,
                entity_type=entity_type,
                predicted_heritage_type=pred["heritage_type"],
                predicted_era=pred["era"],
                predicted_category=pred["category"],
                predicted_region=pred["region"],
                predicted_language=pred["language"],
                predicted_preservation_status=pred["preservation_status"],
                confidence_score=pred["confidence"],
                confidence_breakdown=pred["confidence_breakdown"],
                suggested_tags=pred["suggested_tags"],
                review_status="review_pending",
            )
            self.db.add(classification)

            result_payload = {
                "classification_id": str(classification.id),
                **pred,
            }
            await self.save_result(job, "classification", result_payload, pred["confidence"])
            await self.complete_job(job, result_payload)
            await self.db.flush()
            await self.db.commit()
            return job, classification

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise

    async def _call_classification_api(self, title: str, description: str) -> dict[str, Any]:
        """Production hook — replace with actual ML model call."""
        import os
        import json
        import urllib.request

        api_url = os.getenv("CLASSIFICATION_API_URL", "")
        if not api_url:
            return _mock_classify(title, description)

        payload = json.dumps({"title": title, "description": description}).encode()
        req = urllib.request.Request(
            api_url, data=payload,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
