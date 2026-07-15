import logging
import time

import redis

from app.config import settings
from app.observability.metrics import rate_limit_hits_total

logger = logging.getLogger(__name__)

_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(settings.redis_url)
    return _client


def check_rate_limit(user_ip: str) -> bool:
    """Token bucket rate limiter. Returns True if allowed, False if exceeded."""
    r = get_redis()
    bucket_key = f"rate_limit:{user_ip}"
    last_key = f"rate_limit:{user_ip}:last"

    now = time.time()
    limit = settings.rate_limit_per_minute
    window = 60

    last_refill = float(r.get(last_key) or now)
    tokens = float(r.get(bucket_key) or limit)

    # refill
    elapsed = now - last_refill
    new_tokens = min(limit, tokens + elapsed * (limit / window))
    r.set(last_key, now, ex=window + 10)

    if new_tokens < 1:
        rate_limit_hits_total.inc()
        logger.warning(f"Rate limit exceeded for {user_ip}")
        return False

    r.set(bucket_key, new_tokens - 1, ex=window + 10)
    return True
