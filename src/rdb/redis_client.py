from typing import AsyncGenerator

import redis.asyncio as redis
from redis.asyncio import Redis


async def get_redis() -> AsyncGenerator[Redis, None]:
    client = redis.from_url(
        "redis://localhost:6379/0",
        decode_responses=True,
        socket_timeout=5,
    )
    try:
        await client.ping()
        yield client
    finally:
        await client.aclose()