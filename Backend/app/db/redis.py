import redis.asyncio as redis
from app.core.config import get_settings

settings = get_settings()

redis_client = None

async def connect_redis():
    global redis_client
    redis_client = redis.from_url(settings.REDIS_URI, decode_responses=True)
    print("Connected to Redis")

async def close_redis():
    global redis_client
    if redis_client:
        await redis_client.close()
        print("Closed Redis connection")

async def get_redis():
    if redis_client is None:
        await connect_redis()
    return redis_client
