"""Profile enrichment agent."""
import logging
from typing import Optional
from datetime import datetime
from app.domain.profile import Profile, ProfileEnrichmentResult
from app.services.linkedin_service import get_linkedin_service
from app.utils.name_extractor import extract_first_name, parse_name
from app.exceptions.agent_exceptions import EnrichmentAgentException

logger = logging.getLogger(__name__)


class ProfileEnrichmentAgent:
    """Agent responsible for enriching profile data."""
    
    def __init__(self):
        """Initialize enrichment agent."""
        self.linkedin_service = get_linkedin_service()
    
    async def enrich_profile(
        self,
        linkedin_url: str,
        existing_profile: Optional[Profile] = None
    ) -> ProfileEnrichmentResult:
        """
        Enrich a LinkedIn profile with additional data.
        
        Args:
            linkedin_url: LinkedIn profile URL
            existing_profile: Optional existing profile to update
        
        Returns:
            ProfileEnrichmentResult with enriched profile
        """
        try:
            logger.info(f"Enriching profile: {linkedin_url}")
            
            # Get enriched data from LinkedIn service
            enriched = await self.linkedin_service.enrich_profile(linkedin_url)
            
            if enriched:
                # Profile was enriched successfully
                enriched.enriched_at = datetime.utcnow()
                return ProfileEnrichmentResult(
                    profile=enriched,
                    success=True
                )
            
            # If enrichment failed, create basic profile
            if existing_profile:
                profile = existing_profile
            else:
                # Extract name from URL if possible
                # LinkedIn URLs typically: linkedin.com/in/firstname-lastname
                url_parts = linkedin_url.split("/in/")
                if len(url_parts) > 1:
                    name_part = url_parts[-1].split("-")
                    if len(name_part) >= 2:
                        first_name = name_part[0].capitalize()
                        last_name = " ".join(name_part[1:]).capitalize()
                    else:
                        first_name = name_part[0].capitalize()
                        last_name = None
                else:
                    first_name = None
                    last_name = None
                
                profile = Profile(
                    linkedin_url=linkedin_url,
                    first_name=first_name,
                    last_name=last_name,
                    full_name=f"{first_name} {last_name}".strip() if first_name else None
                )
            
            return ProfileEnrichmentResult(
                profile=profile,
                success=True
            )
        
        except Exception as e:
            logger.error(f"Profile enrichment failed: {e}")
            return ProfileEnrichmentResult(
                profile=existing_profile or Profile(linkedin_url=linkedin_url),
                success=False,
                error=str(e)
            )
    
    async def extract_first_name(self, profile: Profile) -> Optional[str]:
        """Extract first name from profile data."""
        if profile.first_name:
            return profile.first_name
        
        if profile.full_name:
            return extract_first_name(profile.full_name)
        
        return None
