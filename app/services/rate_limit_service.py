"""Rate limiting service."""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
from app.config.settings import get_settings
import redis.asyncio as redis

logger = logging.getLogger(__name__)
settings = get_settings()


class RateLimitService:
    """Service for managing rate limits."""
    
    def __init__(self):
        """Initialize rate limit service."""
        self.redis_client: Optional[redis.Redis] = None
        self._local_cache: Dict[str, list] = {}  # Fallback local cache
    
    async def initialize(self):
        """Initialize Redis connection."""
        if settings.REDIS_URL:
            try:
                self.redis_client = await redis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True
                )
                await self.redis_client.ping()
                logger.info("Redis connection established for rate limiting")
            except Exception as e:
                logger.warning(f"Redis connection failed, using local cache: {e}")
                self.redis_client = None
    
    async def check_rate_limit(
        self,
        key: str,
        limit: int,
        window_seconds: int
    ) -> tuple[bool, Optional[int]]:
        """
        Check if rate limit is exceeded.
        Returns (is_allowed, retry_after_seconds)
        """
        if not settings.RATE_LIMIT_ENABLED:
            return True, None
        
        if self.redis_client:
            return await self._check_redis_rate_limit(key, limit, window_seconds)
        else:
            return await self._check_local_rate_limit(key, limit, window_seconds)
    
    async def _check_redis_rate_limit(
        self,
        key: str,
        limit: int,
        window_seconds: int
    ) -> tuple[bool, Optional[int]]:
        """Check rate limit using Redis."""
        try:
            now = datetime.utcnow()
            window_start = now - timedelta(seconds=window_seconds)
            
            # Use sliding window log algorithm
            pipe = self.redis_client.pipeline()
            pipe.zremrangebyscore(key, 0, window_start.timestamp())
            pipe.zcard(key)
            pipe.zadd(key, {str(now.timestamp()): now.timestamp()})
            pipe.expire(key, window_seconds)
            results = await pipe.execute()
            
            current_count = results[1]
            
            if current_count >= limit:
                # Calculate retry after
                oldest = await self.redis_client.zrange(key, 0, 0, withscores=True)
                if oldest:
                    oldest_time = datetime.fromtimestamp(oldest[0][1])
                    retry_after = int((oldest_time + timedelta(seconds=window_seconds) - now).total_seconds())
                    return False, max(1, retry_after)
                return False, window_seconds
            
            return True, None
        except Exception as e:
            logger.error(f"Redis rate limit check failed: {e}")
            # Fallback to local
            return await self._check_local_rate_limit(key, limit, window_seconds)
    
    async def _check_local_rate_limit(
        self,
        key: str,
        limit: int,
        window_seconds: int
    ) -> tuple[bool, Optional[int]]:
        """Check rate limit using local cache."""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window_seconds)
        
        if key not in self._local_cache:
            self._local_cache[key] = []
        
        # Remove old entries
        self._local_cache[key] = [
            ts for ts in self._local_cache[key]
            if ts > window_start
        ]
        
        if len(self._local_cache[key]) >= limit:
            oldest = min(self._local_cache[key])
            retry_after = int((oldest + timedelta(seconds=window_seconds) - now).total_seconds())
            return False, max(1, retry_after)
        
        self._local_cache[key].append(now)
        return True, None
    
    async def get_remaining(
        self,
        key: str,
        limit: int,
        window_seconds: int
    ) -> int:
        """Get remaining requests in current window."""
        if self.redis_client:
            try:
                now = datetime.utcnow()
                window_start = now - timedelta(seconds=window_seconds)
                count = await self.redis_client.zcount(
                    key,
                    window_start.timestamp(),
                    now.timestamp()
                )
                return max(0, limit - count)
            except Exception as e:
                logger.error(f"Redis get remaining failed: {e}")
        
        # Local fallback
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window_seconds)
        if key in self._local_cache:
            count = sum(1 for ts in self._local_cache[key] if ts > window_start)
            return max(0, limit - count)
        return limit
    
    async def close(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()


# Singleton instance
_rate_limit_service: Optional[RateLimitService] = None


async def get_rate_limit_service() -> RateLimitService:
    """Get rate limit service instance."""
    global _rate_limit_service
    if _rate_limit_service is None:
        _rate_limit_service = RateLimitService()
        await _rate_limit_service.initialize()
    return _rate_limit_service
