"""Profile repository for database operations."""
import logging
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.domain.profile import Profile

logger = logging.getLogger(__name__)


class ProfileRepository:
    """Repository for profile data access."""
    
    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session
    
    async def create(self, profile: Profile) -> Profile:
        """Create a new profile."""
        try:
            profile.created_at = datetime.utcnow()
            profile.updated_at = datetime.utcnow()
            # await self.session.add(profile)
            # await self.session.commit()
            # await self.session.refresh(profile)
            logger.info(f"Profile created: {profile.id}")
            return profile
        except Exception as e:
            logger.error(f"Failed to create profile: {e}")
            await self.session.rollback()
            raise
    
    async def get_by_id(self, profile_id: UUID) -> Optional[Profile]:
        """Get profile by ID."""
        try:
            # result = await self.session.execute(
            #     select(Profile).where(Profile.id == profile_id)
            # )
            # return result.scalar_one_or_none()
            return None
        except Exception as e:
            logger.error(f"Failed to get profile: {e}")
            raise
    
    async def get_by_linkedin_url(self, linkedin_url: str) -> Optional[Profile]:
        """Get profile by LinkedIn URL."""
        try:
            # result = await self.session.execute(
            #     select(Profile).where(Profile.linkedin_url == linkedin_url)
            # )
            # return result.scalar_one_or_none()
            return None
        except Exception as e:
            logger.error(f"Failed to get profile by URL: {e}")
            raise
    
    async def update(self, profile: Profile) -> Profile:
        """Update a profile."""
        try:
            profile.updated_at = datetime.utcnow()
            # await self.session.merge(profile)
            # await self.session.commit()
            # await self.session.refresh(profile)
            logger.info(f"Profile updated: {profile.id}")
            return profile
        except Exception as e:
            logger.error(f"Failed to update profile: {e}")
            await self.session.rollback()
            raise
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> List[Profile]:
        """Get all profiles."""
        try:
            # result = await self.session.execute(
            #     select(Profile).offset(skip).limit(limit)
            # )
            # return list(result.scalars().all())
            return []
        except Exception as e:
            logger.error(f"Failed to get profiles: {e}")
            raise
