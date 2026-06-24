"""
AI Recommendation Engine

Weighted scoring across three signals:
  - Geo Proximity  (40%): Assets within 50km radius scored higher
  - Category Affinity (35%): Matching tags and heritage_type
  - Era Relevance  (25%): Same historical period

Knowledge Graph boosts: edges between nodes in the graph increase affinity score.

Formula:
  score = (0.40 × geo_score) + (0.35 × affinity_score) + (0.25 × era_score)
"""
import uuid
import math
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.ai import AIJob, AIRecommendation, KnowledgeGraphNode, KnowledgeGraphEdge
from app.models.registry import HeritageAsset
from app.services.ai_base import AIBaseService

GEO_WEIGHT = 0.40
AFFINITY_WEIGHT = 0.35
ERA_WEIGHT = 0.25
GEO_RADIUS_KM = 50.0
TOP_N = 10

# Historical period adjacency for era scoring
ERA_ADJACENCY: dict[str, list[str]] = {
    "ancient": ["ancient", "vedic", "maurya", "gupta"],
    "medieval": ["medieval", "sultanate", "mughal", "rajput"],
    "colonial": ["colonial", "british", "portuguese", "mughal"],
    "post-independence": ["post-independence", "colonial"],
    "contemporary": ["contemporary", "post-independence"],
}


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _geo_score(source_lat: Optional[float], source_lon: Optional[float],
               target_lat: Optional[float], target_lon: Optional[float]) -> float:
    if not all([source_lat, source_lon, target_lat, target_lon]):
        return 0.5  # Neutral score when coords unavailable
    dist = _haversine_km(source_lat, source_lon, target_lat, target_lon)
    if dist <= GEO_RADIUS_KM:
        return 1.0 - (dist / GEO_RADIUS_KM) * 0.5  # 0.5 – 1.0 within radius
    return max(0.0, 0.5 - (dist - GEO_RADIUS_KM) / 500.0)


def _affinity_score(source_type: Optional[str], source_tags: list[str],
                    target_type: Optional[str], target_tags: list[str]) -> float:
    score = 0.0
    if source_type and target_type and source_type == target_type:
        score += 0.5
    if source_tags and target_tags:
        overlap = len(set(source_tags) & set(target_tags))
        max_tags = max(len(source_tags), len(target_tags), 1)
        score += 0.5 * (overlap / max_tags)
    return min(score, 1.0)


def _era_score(source_era: Optional[str], target_era: Optional[str]) -> float:
    if not source_era or not target_era:
        return 0.5
    if source_era == target_era:
        return 1.0
    source_adj = ERA_ADJACENCY.get(source_era, [])
    if target_era in source_adj:
        return 0.7
    return 0.2


def _mock_recommendations(asset_id: uuid.UUID, top_n: int = TOP_N) -> list[dict[str, Any]]:
    """Deterministic mock: return synthetic recommendation placeholders."""
    # In tests we return an empty list (no assets in DB)
    return []


class AIRecommendationService(AIBaseService):

    async def generate_recommendations(
        self,
        asset_id: uuid.UUID,
        user_latitude: Optional[float] = None,
        user_longitude: Optional[float] = None,
        requested_by: Optional[uuid.UUID] = None,
    ) -> tuple[AIJob, list[dict[str, Any]]]:

        input_payload = {
            "source_asset_id": str(asset_id),
            "user_latitude": user_latitude,
            "user_longitude": user_longitude,
        }

        job = await self.create_job(
            job_type="recommendation",
            input_payload=input_payload,
            entity_id=asset_id,
            entity_type="heritage_asset",
            requested_by=requested_by,
        )
        await self.start_job(job)

        try:
            if self.mock_mode:
                items = _mock_recommendations(asset_id)
            else:
                items = await self._compute_recommendations(
                    asset_id, user_latitude, user_longitude
                )

            # Persist recommendation row
            rec = AIRecommendation(
                job_id=job.id,
                source_asset_id=asset_id,
                recommendations=items,
                geo_weight=GEO_WEIGHT,
                affinity_weight=AFFINITY_WEIGHT,
                era_weight=ERA_WEIGHT,
                user_latitude=user_latitude,
                user_longitude=user_longitude,
            )
            self.db.add(rec)

            result_payload = {
                "source_asset_id": str(asset_id),
                "recommendations": items,
                "total": len(items),
            }
            await self.save_result(job, "recommendation", result_payload)
            await self.complete_job(job, result_payload)
            await self.db.flush()
            await self.db.commit()
            return job, items

        except Exception as exc:
            await self.fail_job(job, str(exc))
            await self.db.commit()
            raise

    async def _compute_recommendations(
        self,
        source_id: uuid.UUID,
        user_lat: Optional[float],
        user_lon: Optional[float],
    ) -> list[dict[str, Any]]:
        # Load source asset
        res = await self.db.execute(
            select(HeritageAsset).where(HeritageAsset.id == source_id)
        )
        source = res.scalars().first()
        if not source:
            return []

        source_lat = getattr(source, "latitude", None)
        source_lon = getattr(source, "longitude", None)
        # Use user location if provided, otherwise fall back to asset location
        ref_lat = user_lat or source_lat
        ref_lon = user_lon or source_lon

        source_era = getattr(source, "historical_period_id", None)
        source_type = getattr(source, "heritage_type", None)
        source_tags: list[str] = []

        # Load candidate assets
        result = await self.db.execute(
            select(HeritageAsset).where(
                HeritageAsset.id != source_id,
                HeritageAsset.deleted_at.is_(None),
            ).limit(200)
        )
        candidates = result.scalars().all()

        # Load KG edges for graph boost
        kg_res = await self.db.execute(
            select(KnowledgeGraphEdge).where(
                KnowledgeGraphEdge.source_node_id.in_(
                    select(KnowledgeGraphNode.id).where(
                        KnowledgeGraphNode.entity_id == source_id
                    )
                )
            )
        )
        kg_edges = kg_res.scalars().all()
        kg_connected_entity_ids = {str(e.target_node_id) for e in kg_edges}

        scored: list[dict[str, Any]] = []
        for candidate in candidates:
            target_lat = getattr(candidate, "latitude", None)
            target_lon = getattr(candidate, "longitude", None)
            target_era = getattr(candidate, "historical_period_id", None)
            target_type = getattr(candidate, "heritage_type", None)

            geo = _geo_score(ref_lat, ref_lon, target_lat, target_lon)
            affinity = _affinity_score(source_type, source_tags, target_type, [])
            era = _era_score(str(source_era), str(target_era))

            # Knowledge graph boost (add 0.1 if directly connected)
            if str(candidate.id) in kg_connected_entity_ids:
                affinity = min(affinity + 0.1, 1.0)

            score = (GEO_WEIGHT * geo) + (AFFINITY_WEIGHT * affinity) + (ERA_WEIGHT * era)

            dist = None
            if ref_lat and ref_lon and target_lat and target_lon:
                dist = round(_haversine_km(ref_lat, ref_lon, target_lat, target_lon), 2)

            scored.append({
                "asset_id": str(candidate.id),
                "title": candidate.title,
                "score": round(score, 4),
                "geo_score": round(geo, 4),
                "affinity_score": round(affinity, 4),
                "era_score": round(era, 4),
                "distance_km": dist,
                "reason": f"Similar {target_type or 'heritage'} in {target_era or 'same era'}",
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:TOP_N]
