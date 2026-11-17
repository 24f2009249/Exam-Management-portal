
import redis
import json

# Separate Redis database for application caching
cache_redis = redis.Redis(
    host="localhost",
    port=6379,
    db=2,
    decode_responses=True
)


def get_cache(key):
    try:
        cached_data = cache_redis.get(key)

        if cached_data is not None:
            return json.loads(cached_data)

        return None

    except redis.RedisError as e:
        print("Redis cache read error:", e)
        return None


def set_cache(key, data, expiry=300):
    try:
        cache_redis.setex(
            key,
            expiry,
            json.dumps(data)
        )
        return True

    except (redis.RedisError, TypeError) as e:
        print("Redis cache write error:", e)
        return False


def delete_cache(key):
    try:
        cache_redis.delete(key)

    except redis.RedisError as e:
        print("Redis cache delete error:", e)


def delete_cache_pattern(pattern):
    try:
        keys = cache_redis.scan_iter(match=pattern)

        for key in keys:
            cache_redis.delete(key)

    except redis.RedisError as e:
        print("Redis cache pattern deletion error:", e)
