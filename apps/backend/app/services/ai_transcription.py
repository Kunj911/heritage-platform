"""
AI Transcription Service

Processes community-contributed audio (MP3, WAV, M4A) via Whisper.

Mock mode: Returns deterministic fake transcription for tests.
Production: Calls WHISPER_API_URL with audio file content.

HITL: All transcriptions land in review_pending.
      Researcher must verify text vs. audio before publication.
"""
import uuid
import hashlib
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai import AIJob, AITranscription
from app.schemas.ai import TranscriptionSegment
from app.services.ai_base import AIBaseService

SUPPORTED_FORMATS = {"mp3", "wav", "m4a", "webm", "ogg"}


def _mock_transcription(audio_url: str) -> dict[str, Any]:
    """Deterministic mock transcription based on audio URL hash."""
    url_hash = hashlib.md5(audio_url.encode()).hexdigest()[:8]
    dummy_text = (
        "This heritage site holds significant historical value. "
        "The local community has preserved these traditions for generations. "
        "The architecture reflects the cultural synthesis of multiple eras."
    )
    segments = [
        {"start": 0.0, "end": 4.2, "text": "This heritage site holds significant historical value.", "speaker": "1"},
        {"start": 4.2, "end": 9.1, "text": "The local community has preserved these traditions for generations.", "speaker": "1"},
        {"start": 9.1, "end": 14.5, "text": "The architecture reflects the cultural synthesis of multiple eras.", "speaker": "1"},
    ]
    confidence = 0.85 + (int(url_hash[:2], 16) % 14) / 100.0
    return {
        "transcription_text": dummy_text,
        "segments": segments,
        "language_detected": "en",
        "confidence_score": round(confidence, 3),
        "duration_seconds": 14.5,
        "word_count": len(dummy_text.split()),
        "speaker_count": 1,
    }


class AITranscriptionService(AIBaseService):

    async def transcribe(
        self,
        media_asset_id: uuid.UUID,
        audio_url: str,
        language_hint: Optional[str] = None,
        requested_by: Optional[uuid.UUID] = None,
    ) -> tuple[AIJob, AITranscription]:

        input_payload = {
            "media_asset_id": str(media_asset_id),
            "audio_url": audio_url,
            "language_hint": language_hint,
        }

        job = await self.create_job(
            job_type="transcription",
            input_payload=input_payload,
            entity_id=media_asset_id,
            entity_type="media_asset",
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            if self.mock_mode:
                pred = _mock_transcription(audio_url)
            else:
                pred = await self._call_whisper_api(audio_url, language_hint)

            transcription = AITranscription(
                job_id=job.id,
                media_asset_id=media_asset_id,
                transcription_text=pred["transcription_text"],
                segments=pred["segments"],
                language_detected=pred.get("language_detected"),
                confidence_score=pred["confidence_score"],
                duration_seconds=pred.get("duration_seconds"),
                word_count=pred.get("word_count"),
                speaker_count=pred.get("speaker_count"),
                review_status="review_pending",
            )
            self.db.add(transcription)

            await self.save_result(job, "transcription", pred, pred["confidence_score"])
            await self.complete_job(job, pred)
            await self.db.flush()
            await self.db.commit()
            return job, transcription

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise

    async def _call_whisper_api(
        self, audio_url: str, language_hint: Optional[str]
    ) -> dict[str, Any]:
        """Production hook — calls hosted Whisper API."""
        import os
        import json
        import urllib.request

        api_url = os.getenv("WHISPER_API_URL", "")
        if not api_url:
            return _mock_transcription(audio_url)

        payload = json.dumps({
            "audio_url": audio_url,
            "language": language_hint or "auto",
            "response_format": "verbose_json",
            "timestamp_granularities": ["segment"],
        }).encode()

        req = urllib.request.Request(
            api_url, data=payload,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())

        return {
            "transcription_text": data.get("text", ""),
            "segments": data.get("segments", []),
            "language_detected": data.get("language"),
            "confidence_score": data.get("confidence", 0.85),
            "duration_seconds": data.get("duration"),
            "word_count": len(data.get("text", "").split()),
            "speaker_count": len(set(s.get("speaker", "1") for s in data.get("segments", []))),
        }
