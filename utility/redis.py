from typing import Optional
from django_redis import get_redis_connection
from django.core.exceptions import ImproperlyConfigured
from redis.exceptions import RedisError
import logging

logger = logging.getLogger(__name__)


class RedisService:
    """
    Simplified Redis service for OTP operations.
    """
    
    def __init__(self, alias: str = "default"):
        try:
            self.connection = get_redis_connection(alias)
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            raise ImproperlyConfigured(f"Redis connection failed: {e}")
    
    def set(self, key: str, value: str, ttl: Optional[int] = None) -> bool:
        """Set a key-value pair with optional TTL."""
        try:
            return bool(self.connection.set(key, value, ex=ttl))
        except RedisError as e:
            logger.error(f"Failed to set key '{key}': {e}")
            return False
    
    def get(self, key: str) -> Optional[str]:
        """Get value by key."""
        try:
            val = self.connection.get(key)
            return val.decode("utf-8") if val else None
        except RedisError as e:
            logger.error(f"Failed to get key '{key}': {e}")
            return None
    
    def delete(self, *keys: str) -> int:
        """Delete one or more keys."""
        try:
            return self.connection.delete(*keys)
        except RedisError as e:
            logger.error(f"Failed to delete keys: {e}")
            return 0
    
    def incr(self, key: str) -> int:
        """Increment a counter."""
        try:
            return int(self.connection.incr(key))
        except RedisError as e:
            logger.error(f"Failed to increment key '{key}': {e}")
            return 0
    
    def expire(self, key: str, ttl: int) -> bool:
        """Set expiration for a key."""
        try:
            return bool(self.connection.expire(key, ttl))
        except RedisError as e:
            logger.error(f"Failed to set expiration for key '{key}': {e}")
            return False