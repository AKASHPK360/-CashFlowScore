import json
import redis

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

CACHE_TTL = 300

def get_cache(key):
    print("Checking cache:", key)

    value = redis_client.get(key)

    print("Cache value:", value)

    if value:
        return json.loads(value)

    return None


def set_cache(key, value):
    print("Saving cache:", key)

    redis_client.setex(
        key,
        CACHE_TTL,
        json.dumps(value)
    )