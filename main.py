from functools import lru_cache
from time import time
from redis.asyncio import Redis
import random

@lru_cache
def get_redis() -> Redis:
    return Redis(host="localhost", port=6379)

class RateLimiter:
    def __init__(self, redis: Redis):
        self._redis = redis


    async def is_limited(
            self,
            ip_address: str,
            endpoint: str,
            max_requests: int,
            window_seconds:int,
    ) ->bool:
        key= f"rate_limiter:{endpoint}:{ip_address}"

        current_ms = time() * 1000
        window_start_ms = current_ms - window_seconds * 1000

        current_request = f"{current_ms}-{random.randint(0,100_000)}"

        async with self._redis.pipeline(transaction=True) as pipe:
            await pipe.zremrangebyscore(key, 0, window_start_ms)

            await pipe.zcard(key)