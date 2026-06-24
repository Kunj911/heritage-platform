"""
Redis-backed caching layer for relationship calculations.

Relationship lookups can be expensive for large trees (100K+ persons).
This cache stores resolved relationships with configurable TTL.

Cache key format:
    relationship:{family_id}:{person_a_id}:{person_b_id}

Cache value:
    {
        "label": "...",
        "relationship_type": "...",
        "path_length": 2,
        "blood_relation": true,
        "maternal_side": false,
        "generation_difference": 1,
        "via_spouse": false
    }

Invalidation triggers:
    - Person created/deleted in family
    - Parent-child relationship added/removed
    - Marriage added/removed/updated
"""

from __future__ import annotations
import json
from typing import Optional
from uuid import UUID

from app.core.config import settings

try:
    import redis.asyncio as aioredis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


RELATIONSHIP_CACHE_TTL = 3600  # 1 hour
GENERATION_CACHE_TTL = 7200     # 2 hours

CACHE_PREFIX_RELATIONSHIP = "relationship"
CACHE_PREFIX_GENERATION = "generation"
CACHE_PREFIX_FAMILY_INVALIDATION = "family_version"


class RelationshipCache:
    """Async Redis cache for relationship engine results."""

    def __init__(self) -> None:
        self._client: Optional[aioredis.Redis] = None
        self._enabled = REDIS_AVAILABLE and bool(settings.REDIS_URL)

    async def _get_client(self) -> Optional[aioredis.Redis]:
        if not self._enabled:
            return None
        if self._client is None:
            self._client = aioredis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
            )
        return self._client

    def _rel_key(self, family_id: UUID, person_a: UUID, person_b: UUID) -> str:
        return f"{CACHE_PREFIX_RELATIONSHIP}:{family_id}:{person_a}:{person_b}"

    def _gen_key(self, family_id: UUID) -> str:
        return f"{CACHE_PREFIX_GENERATION}:{family_id}"

    def _fam_ver_key(self, family_id: UUID) -> str:
        return f"{CACHE_PREFIX_FAMILY_INVALIDATION}:{family_id}"

    async def _try(self, fn, *args, **kwargs):
        try:
            client = await self._get_client()
            if not client:
                return None
            return await fn(*args, **kwargs)
        except Exception:
            return None

    async def get_relationship(
        self, family_id: UUID, person_a: UUID, person_b: UUID
    ) -> Optional[dict]:
        raw = await self._try(
            lambda: self._client.get(self._rel_key(family_id, person_a, person_b))
        )
        if raw:
            return json.loads(raw)
        return None

    async def set_relationship(
        self, family_id: UUID, person_a: UUID, person_b: UUID, data: dict
    ) -> None:
        await self._try(
            lambda: self._client.setex(
                self._rel_key(family_id, person_a, person_b),
                RELATIONSHIP_CACHE_TTL,
                json.dumps(data, default=str),
            )
        )

    async def get_generations(self, family_id: UUID) -> Optional[dict]:
        raw = await self._try(
            lambda: self._client.get(self._gen_key(family_id))
        )
        if raw:
            return json.loads(raw)
        return None

    async def set_generations(self, family_id: UUID, data: dict) -> None:
        await self._try(
            lambda: self._client.setex(
                self._gen_key(family_id),
                GENERATION_CACHE_TTL,
                json.dumps(data, default=str),
            )
        )

    async def invalidate_family(self, family_id: UUID) -> None:
        client = await self._get_client()
        if not client:
            return
        try:
            pattern = f"{CACHE_PREFIX_RELATIONSHIP}:{family_id}:*"
            cursor = 0
            while True:
                cursor, keys = await client.scan(cursor=cursor, match=pattern, count=100)
                if keys:
                    await client.delete(*keys)
                if cursor == 0:
                    break
            await client.delete(self._gen_key(family_id))
        except Exception:
            pass

    async def close(self) -> None:
        if self._client:
            await self._client.close()


# Global singleton
relationship_cache = RelationshipCache()
