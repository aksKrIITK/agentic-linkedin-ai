"""Compliance and policy agent."""
import logging
from typing import Optional
from app.domain.connection_request import ConnectionRequest
from app.services.rate_limit_service import get_rate_limit_service
from app.config.settings import get_settings
from app.exceptions.agent_exceptions import ComplianceException, RateLimitException

logger = logging.getLogger(__name__)
settings = get_settings()


class ComplianceAgent:
    """Agent responsible for compliance and policy enforcement."""
    
    def __init__(self):
        """Initialize compliance agent."""
        self.rate_limit_service = None
    
    async def ensure_initialized(self):
        """Ensure rate limit service is initialized."""
        if self.rate_limit_service is None:
            self.rate_limit_service = await get_rate_limit_service()
    
    async def validate_request(
        self,
        connection_request: ConnectionRequest
    ) -> tuple[bool, Optional[str]]:
        """
        Validate a connection request against policies.
        
        Returns:
            (is_valid, error_message)
        """
        try:
            await self.ensure_initialized()
            
            # Check rate limits
            if self.rate_limit_service:
                is_allowed, retry_after = await self.rate_limit_service.check_rate_limit(
                    key="linkedin_connections",
                    limit=settings.LINKEDIN_RATE_LIMIT_PER_HOUR,
                    window_seconds=3600
                )
                
                if not is_allowed:
                    raise RateLimitException(
                        f"Rate limit exceeded. Retry after {retry_after} seconds",
                        retry_after=retry_after
                    )
            
            # Check daily limit
            if self.rate_limit_service:
                is_allowed, retry_after = await self.rate_limit_service.check_rate_limit(
                    key="linkedin_connections_daily",
                    limit=settings.LINKEDIN_RATE_LIMIT_PER_DAY,
                    window_seconds=86400
                )
                
                if not is_allowed:
                    raise RateLimitException(
                        f"Daily rate limit exceeded. Retry after {retry_after} seconds",
                        retry_after=retry_after
                    )
            
            # Validate note content
            if connection_request.note:
                note_content = connection_request.note.content
                if len(note_content) < 10:
                    return False, "Note is too short (minimum 10 characters)"
                
                if len(note_content) > 300:
                    return False, "Note exceeds maximum length (300 characters)"
                
                # Check for spam indicators
                if self._contains_spam_indicators(note_content):
                    return False, "Note contains spam indicators"
            
            # All checks passed
            return True, None
        
        except RateLimitException:
            raise
        except Exception as e:
            logger.error(f"Compliance validation failed: {e}")
            raise ComplianceException(f"Validation failed: {e}")
    
    def _contains_spam_indicators(self, content: str) -> bool:
        """Check if content contains spam indicators."""
        spam_keywords = [
            "buy now", "click here", "limited time", "act now",
            "make money", "get rich", "guaranteed", "100% free"
        ]
        
        content_lower = content.lower()
        for keyword in spam_keywords:
            if keyword in content_lower:
                return True
        
        # Check for excessive capitalization
        if len([c for c in content if c.isupper()]) > len(content) * 0.5:
            return True
        
        return False
    
    async def check_terms_of_service(self) -> bool:
        """Check if operations comply with LinkedIn ToS."""
        # In production, this would check against current ToS
        # For now, return True
        return True
