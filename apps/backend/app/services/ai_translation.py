"""
AI Translation Service

Supports: English (en), Hindi (hi), Gujarati (gu),
          Tamil (ta), Marathi (mr), Bengali (bn)

Confidence threshold:
  < 0.90 → low_confidence_flagged = True (mandatory human review)
  ≥ 0.90 → standard review_pending flow

Fallback: If translation fails, source text is preserved.
HITL: All translations require Researcher approval before publication.
Version tracking: Each edit creates a new version row.
"""
import uuid
import hashlib
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import AIJob, AITranslation
from app.services.ai_base import AIBaseService

LOW_CONFIDENCE_THRESHOLD = 0.90

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "gu": "Gujarati",
    "ta": "Tamil",
    "mr": "Marathi",
    "bn": "Bengali",
}

# Mock translation dictionary — deterministic test placeholders
_MOCK_TRANSLATIONS: dict[str, str] = {
    "hi": "[हिंदी अनुवाद उपलब्ध है]",
    "gu": "[ગુજરાતી અનુવાદ ઉપલબ્ધ છે]",
    "ta": "[தமிழ் மொழிபெயர்ப்பு கிடைக்கிறது]",
    "mr": "[मराठी भाषांतर उपलब्ध आहे]",
    "bn": "[বাংলা অনুবাদ পাওয়া যাচ্ছে]",
    "en": "[English translation available]",
}


def _mock_translate(source_text: str, source_lang: str, target_lang: str) -> dict[str, Any]:
    """Deterministic mock translation for tests."""
    text_hash = int(hashlib.md5(source_text.encode()).hexdigest()[:6], 16)
    confidence = 0.80 + (text_hash % 19) / 100.0  # 0.80 – 0.98
    translated = _MOCK_TRANSLATIONS.get(target_lang, f"[{target_lang} translation]")
    return {
        "translated_text": translated,
        "confidence_score": round(confidence, 3),
        "low_confidence_flagged": confidence < LOW_CONFIDENCE_THRESHOLD,
    }


class AITranslationService(AIBaseService):

    async def translate(
        self,
        source_text: str,
        source_language: str,
        target_language: str,
        entity_id: Optional[uuid.UUID] = None,
        entity_type: Optional[str] = None,
        field_name: Optional[str] = None,
        requested_by: Optional[uuid.UUID] = None,
    ) -> tuple[AIJob, AITranslation]:

        input_payload = {
            "source_language": source_language,
            "target_language": target_language,
            "text_length": len(source_text),
            "entity_id": str(entity_id) if entity_id else None,
            "entity_type": entity_type,
            "field_name": field_name,
        }

        job = await self.create_job(
            job_type="translation",
            input_payload=input_payload,
            entity_id=entity_id,
            entity_type=entity_type or "text",
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            if self.mock_mode:
                pred = _mock_translate(source_text, source_language, target_language)
            else:
                pred = await self._call_translation_api(source_text, source_language, target_language)

            translation = AITranslation(
                job_id=job.id,
                source_language=source_language,
                target_language=target_language,
                source_text=source_text,
                translated_text=pred["translated_text"],
                confidence_score=pred["confidence_score"],
                low_confidence_flagged=pred["low_confidence_flagged"],
                entity_id=entity_id,
                entity_type=entity_type,
                field_name=field_name,
                review_status="review_pending",
                version=1,
                is_latest=True,
            )
            self.db.add(translation)

            result_payload = {
                "translation_id": str(translation.id),
                "translated_text": pred["translated_text"],
                "confidence_score": pred["confidence_score"],
                "low_confidence_flagged": pred["low_confidence_flagged"],
                "source_language": source_language,
                "target_language": target_language,
            }
            await self.save_result(job, "translation", result_payload, pred["confidence_score"])
            await self.complete_job(job, result_payload)
            await self.db.flush()
            await self.db.commit()
            return job, translation

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise

    async def _call_translation_api(
        self, source_text: str, source_lang: str, target_lang: str
    ) -> dict[str, Any]:
        """Production hook — replace with actual translation API (e.g. Google Translate, IndicTrans2)."""
        import os
        import json
        import urllib.request

        api_url = os.getenv("TRANSLATION_API_URL", "")
        if not api_url:
            return _mock_translate(source_text, source_lang, target_lang)

        payload = json.dumps({
            "source_text": source_text,
            "source_language": source_lang,
            "target_language": target_lang,
        }).encode()

        req = urllib.request.Request(
            api_url, data=payload,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())

        confidence = data.get("confidence", 0.85)
        return {
            "translated_text": data.get("translated_text", source_text),
            "confidence_score": confidence,
            "low_confidence_flagged": confidence < LOW_CONFIDENCE_THRESHOLD,
        }
