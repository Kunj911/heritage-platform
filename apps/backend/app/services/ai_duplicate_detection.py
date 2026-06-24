"""
Duplicate Detection Service

Calculates text similarity between a new contribution and existing heritage
assets using cosine similarity on TF-IDF vectors (mock) or dense embeddings
(production). Flags pairs with similarity > 0.88 for human review.

HITL: Never auto-merges. All flagged duplicates require Researcher review.
"""
import uuid
import math
import re
from collections import Counter
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.ai import AIJob
from app.models.registry import HeritageAsset
from app.schemas.ai import DuplicateMatch
from app.services.ai_base import AIBaseService

DUPLICATE_THRESHOLD = 0.88


def _tokenize(text: str) -> list[str]:
    """Simple whitespace + punctuation tokenizer."""
    return re.findall(r"\b\w+\b", text.lower())


def _tf_idf_vector(tokens: list[str]) -> dict[str, float]:
    """Lightweight TF representation (no corpus IDF — suitable for pairwise mock)."""
    if not tokens:
        return {}
    freq = Counter(tokens)
    total = len(tokens)
    return {term: count / total for term, count in freq.items()}


def _cosine_similarity(vec_a: dict[str, float], vec_b: dict[str, float]) -> float:
    """Cosine similarity between two term-frequency vectors."""
    if not vec_a or not vec_b:
        return 0.0
    common = set(vec_a) & set(vec_b)
    dot = sum(vec_a[t] * vec_b[t] for t in common)
    mag_a = math.sqrt(sum(v * v for v in vec_a.values()))
    mag_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return dot / (mag_a * mag_b)


class DuplicateDetectionService(AIBaseService):

    async def detect_duplicates(
        self,
        contribution_id: uuid.UUID,
        title: str,
        description: Optional[str] = None,
        metadata: Optional[dict[str, Any]] = None,
        requested_by: Optional[uuid.UUID] = None,
    ) -> tuple[AIJob, list[DuplicateMatch]]:
        """
        Scan existing published heritage assets for duplicates.
        Returns the created job and a list of DuplicateMatch objects.
        """
        input_payload = {
            "contribution_id": str(contribution_id),
            "title": title,
            "description": description or "",
        }

        job = await self.create_job(
            job_type="duplicate_detection",
            input_payload=input_payload,
            entity_id=contribution_id,
            entity_type="contribution",
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            matches = await self._run_detection(title, description or "", job.id)

            result_payload = {
                "contribution_id": str(contribution_id),
                "threshold": DUPLICATE_THRESHOLD,
                "has_duplicates": len(matches) > 0,
                "matches": [m.model_dump() for m in matches],
            }
            await self.save_result(job, "duplicate_detection", result_payload)
            await self.complete_job(job, result_payload)
            await self.db.commit()
            return job, matches

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise

    async def _run_detection(
        self,
        query_title: str,
        query_description: str,
        job_id: uuid.UUID,
    ) -> list[DuplicateMatch]:
        matches: list[DuplicateMatch] = []

        if self.mock_mode:
            # Deterministic mock: return empty list (no duplicates in test context)
            return matches

        # Production path: scan published assets
        result = await self.db.execute(
            select(HeritageAsset).where(
                HeritageAsset.deleted_at.is_(None)
            ).limit(500)  # Scan most recent 500 for performance
        )
        assets = result.scalars().all()

        query_title_vec = _tf_idf_vector(_tokenize(query_title))
        query_desc_vec = _tf_idf_vector(_tokenize(query_description))

        for asset in assets:
            # Title similarity
            asset_title_vec = _tf_idf_vector(_tokenize(asset.title or ""))
            title_sim = _cosine_similarity(query_title_vec, asset_title_vec)

            # Description similarity
            desc_sim = 0.0
            if query_description and asset.description:
                asset_desc_vec = _tf_idf_vector(_tokenize(asset.description or ""))
                desc_sim = _cosine_similarity(query_desc_vec, asset_desc_vec)

            # Combined similarity (title weighted higher)
            combined = (title_sim * 0.7) + (desc_sim * 0.3)

            if combined >= DUPLICATE_THRESHOLD:
                sim_type = "title" if title_sim >= DUPLICATE_THRESHOLD else "description"
                matches.append(
                    DuplicateMatch(
                        asset_id=asset.id,
                        title=asset.title,
                        similarity_score=round(combined, 4),
                        similarity_type=sim_type,
                    )
                )

        return sorted(matches, key=lambda m: m.similarity_score, reverse=True)
