"""Memory agent to avoid duplicate requests."""
import logging
from typing import Optional
from datetime import datetime, timedelta
from app.domain.profile import Profile
from app.repositories.profile_repository import ProfileRepository
from app.exceptions.agent_exceptions import MemoryException

logger = logging.getLogger(__name__)


class MemoryAgent:
    """Agent responsible for memory and duplicate detection."""
    
    def __init__(self, profile_repository: ProfileRepository):
        """Initialize memory agent."""
        self.profile_repository = profile_repository
    
    async def check_duplicate(
        self,
        linkedin_url: str,
        lookback_days: int = 90
    ) -> tuple[bool, Optional[Profile]]:
        """
        Check if a profile has been contacted recently.
        Returns (is_duplicate, existing_profile)
        """
        try:
            # Check if profile exists
            profile = await self.profile_repository.get_by_linkedin_url(linkedin_url)
            
            if not profile:
                return False, None
            
            # Check if there's a recent connection request
            # This would require checking connection_request repository
            # For now, we'll just check if profile exists
            logger.info(f"Profile found in memory: {linkedin_url}")
            return True, profile
        
        except Exception as e:
            logger.error(f"Memory check failed: {e}")
            raise MemoryException(f"Failed to check memory: {e}")
    
    async def remember_profile(self, profile: Profile) -> Profile:
        """Store a profile in memory."""
        try:
            existing = await self.profile_repository.get_by_linkedin_url(profile.linkedin_url)
            if existing:
                # Update existing profile
                existing.first_name = profile.first_name or existing.first_name
                existing.last_name = profile.last_name or existing.last_name
                existing.full_name = profile.full_name or existing.full_name
                existing.headline = profile.headline or existing.headline
                existing.company = profile.company or existing.company
                existing.designation = profile.designation or existing.designation
                existing.enriched_at = profile.enriched_at or existing.enriched_at
                existing.updated_at = datetime.utcnow()
                return await self.profile_repository.update(existing)
            else:
                return await self.profile_repository.create(profile)
        except Exception as e:
            logger.error(f"Failed to remember profile: {e}")
            raise MemoryException(f"Failed to remember profile: {e}")
    
    async def get_recent_profiles(
        self,
        days: int = 7
    ) -> list[Profile]:
        """Get recently contacted profiles."""
        try:
            since = datetime.utcnow() - timedelta(days=days)
            # This would require connection_request repository integration
            # For now, return empty list
            return []
        except Exception as e:
            logger.error(f"Failed to get recent profiles: {e}")
            raise MemoryException(f"Failed to get recent profiles: {e}")
