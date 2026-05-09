import asyncio
import logging
from collections import defaultdict, deque
from time import monotonic

from fastapi import HTTPException, Request, status

from app.core.config import settings

logger = logging.getLogger(__name__)

try:
    import redis.asyncio as redis_async
except Exception:
    redis_async = None


_FALLBACK_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
_FALLBACK_LOCK = asyncio.Lock()
_REDIS_CLIENT = None
_REDIS_INIT_LOCK = asyncio.Lock()


def _extract_client_ip(request: Request) -> str:
    x_forwarded_for = request.headers.get("x-forwarded-for")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _effective_limit(requests: int) -> int:
    if settings.is_production:
        return requests
    if requests == settings.RATE_LIMIT_DEFAULT_REQUESTS_PROD:
        return settings.RATE_LIMIT_DEFAULT_REQUESTS_DEV
    return requests


async def _get_redis_client():
    global _REDIS_CLIENT

    if _REDIS_CLIENT is not None:
        return _REDIS_CLIENT

    if not settings.RATE_LIMIT_USE_REDIS or redis_async is None:
        return None

    async with _REDIS_INIT_LOCK:
        if _REDIS_CLIENT is not None:
            return _REDIS_CLIENT
        try:
            client = redis_async.from_url(
                settings.redis_connection_url,
                decode_responses=True,
                socket_timeout=0.5,
                socket_connect_timeout=0.5,
            )
            await client.ping()
            _REDIS_CLIENT = client
            logger.info("Redis rate limiter connected")
        except Exception as exc:
            logger.warning(f"Redis unavailable for rate limiting; using in-memory fallback: {exc}")
            _REDIS_CLIENT = None

    return _REDIS_CLIENT


async def _hit_fallback(key: str, max_requests: int, window_seconds: int) -> bool:
    now = monotonic()
    cutoff = now - window_seconds

    async with _FALLBACK_LOCK:
        entries = _FALLBACK_BUCKETS[key]
        while entries and entries[0] <= cutoff:
            entries.popleft()

        if len(entries) >= max_requests:
            return False

        entries.append(now)
        return True


async def _hit_redis(key: str, max_requests: int, window_seconds: int) -> bool:
    client = await _get_redis_client()
    if client is None:
        return await _hit_fallback(key, max_requests, window_seconds)

    now_ms = int(monotonic() * 1000)
    window_ms = int(window_seconds * 1000)
    min_score = now_ms - window_ms
    redis_key = f"ratelimit:{key}"

    try:
        pipe = client.pipeline()
        pipe.zremrangebyscore(redis_key, 0, min_score)
        pipe.zcard(redis_key)
        pipe.zadd(redis_key, {str(now_ms): now_ms})
        pipe.expire(redis_key, window_seconds + 1)
        _, current_count, _, _ = await pipe.execute()
        return int(current_count) < max_requests
    except Exception as exc:
        logger.warning(f"Redis rate limit check failed; using in-memory fallback: {exc}")
        return await _hit_fallback(key, max_requests, window_seconds)


def rate_limit(bucket: str, requests: int = 100, window: int = 60):
    async def dependency(request: Request) -> None:
        client_id = _extract_client_ip(request)
        max_requests = _effective_limit(requests)
        allowed = await _hit_redis(f"{bucket}:{client_id}", max_requests, window)
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later.",
            )

    return dependency
