import time

from app.config import MAX_TOKENS, REFILL_RATE


def is_allowed(client_id: str, redis):
    try:
        now = time.time()
        key = f"bucket:{client_id}"

        bucket = redis.hgetall(key)

        tokens = float(bucket.get("tokens", MAX_TOKENS))
        last = float(bucket.get("last", now))

        # Refill tokens based on elapsed time
        tokens = min(MAX_TOKENS, tokens + (now - last) * REFILL_RATE)

        if tokens < 1:
            return False

        redis.hset(
            key,
            mapping={
                "tokens": tokens - 1,
                "last": now,
            },
        )
        return True
    except Exception:
        # If Redis operation fails, allow the request (fail-open)
        # Re-raise to be handled by middleware
        raise
