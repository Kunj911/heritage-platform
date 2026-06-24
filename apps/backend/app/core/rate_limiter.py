"""
Redis-backed distributed rate limiter using sliding window algorithm.
Works correctly across multiple Uvicorn workers and horizontal pod scaling.
Falls back to in-memory sliding window if Redis is unavailable.
"""
import logging
import time
from collections import defaultdict
from fastapi import Request, HTTPException, status

logger = logging.getLogger("app.core.rate_limiter")

_redis_client = None
_in_memory_store: dict[str, list[float]] = defaultdict(list)

def set_redis_client(client) -> None:
    global _redis_client
    _redis_client = client

def reset_rate_limiter() -> None:
    _in_memory_store.clear()

async def rate_limit(
    request: Request,
    key_prefix: str,
    max_requests: int = 10,
    window_seconds: int = 60,
) -> None:
    from app.core.config import settings
    if settings.APP_ENV == "development":
        max_requests = 120
        window_seconds = 60
    client_ip = request.client.host if request.client else "unknown"
    bucket_key = f"rl:{key_prefix}:{client_ip}"

    if _redis_client is not None:
        try:
            now_ms = int(time.time() * 1000)
            window_ms = window_seconds * 1000
            cutoff = now_ms - window_ms

            pipe = _redis_client.pipeline()
            pipe.zremrangebyscore(bucket_key, 0, cutoff)
            pipe.zcard(bucket_key)
            pipe.zadd(bucket_key, {str(now_ms): now_ms})
            pipe.expire(bucket_key, window_seconds + 1)
            results = await pipe.execute()

            current_count = results[1]
            if current_count >= max_requests:
                logger.warning(f"Rate limit exceeded: {bucket_key} ({current_count}/{max_requests})")
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Try again in {window_seconds} seconds.",
                    headers={"Retry-After": str(window_seconds)}
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.warning(f"Rate limiter Redis error (allowing request): {e}")
    else:
        now = time.time()
        window_start = now - window_seconds
        timestamps = _in_memory_store[bucket_key]
        timestamps[:] = [t for t in timestamps if t > window_start]
        if len(timestamps) >= max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Try again in {window_seconds} seconds.",
                headers={"Retry-After": str(window_seconds)}
            )
        timestamps.append(now)
