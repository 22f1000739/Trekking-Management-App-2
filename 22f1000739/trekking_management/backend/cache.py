import json
import redis as redis_lib

from config import Config

redis_client = redis_lib.Redis(
    host=Config.REDIS_HOST,
    port=Config.REDIS_PORT,
    db=Config.REDIS_DB,
    decode_responses=True,
)

CACHE_EXPIRY_SECONDS = 60  # cached trek data expires after 1 minute


def get_cache(key):
    """
    Wrapped in try/except on purpose: if Redis isn't running (e.g. a
    student forgot to start it before a demo), the API should still
    work correctly - just without the speed benefit of caching,
    instead of throwing a 500 error.
    """
    try:
        value = redis_client.get(key)
        return json.loads(value) if value else None
    except Exception as e:
        print(f"Redis GET failed for '{key}': {e}")
        return None


def set_cache(key, value, expiry=CACHE_EXPIRY_SECONDS):
    try:
        redis_client.setex(key, expiry, json.dumps(value))
    except Exception as e:
        print(f"Redis SET failed for '{key}': {e}")


def delete_cache(*keys):
    try:
        if keys:
            redis_client.delete(*keys)
    except Exception as e:
        print(f"Redis DELETE failed: {e}")


def delete_cache_pattern(pattern):
    """Deletes every key matching a pattern, e.g. 'treks:*'."""
    try:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
    except Exception as e:
        print(f"Redis pattern delete failed for '{pattern}': {e}")


def invalidate_trek_cache(trek_id=None):
    """
    Call this after ANY write that could change what a trekker sees
    in the trek list or a trek's detail page: create, update, delete,
    staff slot/status change, or a booking/cancellation changing
    available_slots.
    """
    delete_cache_pattern("treks:*")
    if trek_id:
        delete_cache(f"trek:{trek_id}")
