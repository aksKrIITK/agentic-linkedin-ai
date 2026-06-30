"""Orchestrator agent that coordinates all other agents."""
import logging
from typing import List, Optional
from app.domain.campaign import Campaign
from app.domain.profile import Profile
from app.domain.connection_request import ConnectionRequest
from app.domain.note import Note
from app.agents.discovery.target_discovery_agent import TargetDiscoveryAgent
from app.agents.enrichment.profile_enrichment_agent import ProfileEnrichmentAgent
from app.agents.note_generation.connection_note_agent import ConnectionNoteAgent
from app.agents.policy.compliance_agent import ComplianceAgent
from app.agents.sender.connection_sender_agent import ConnectionSenderAgent
from app.agents.memory.memory_agent import MemoryAgent
from app.agents.audit.audit_agent import AuditAgent
from app.repositories.profile_repository import ProfileRepository
from app.repositories.audit_repository import AuditRepository
from app.agents.orchestrator.state_machine import create_state_machine
from app.exceptions.agent_exceptions import OrchestratorException

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """Orchestrator that coordinates all agents."""
    
    def __init__(
        self,
        profile_repository: ProfileRepository,
        audit_repository: AuditRepository
    ):
        """Initialize orchestrator with dependencies."""
        self.discovery_agent = TargetDiscoveryAgent()
        self.enrichment_agent = ProfileEnrichmentAgent()
        self.note_agent = ConnectionNoteAgent()
        self.compliance_agent = ComplianceAgent()
        self.sender_agent = ConnectionSenderAgent()
        self.memory_agent = MemoryAgent(profile_repository)
        self.audit_agent = AuditAgent(audit_repository)
        self.state_machine = create_state_machine()
    
    async def process_campaign(self, campaign: Campaign) -> List[ConnectionRequest]:
        """
        Process a campaign and generate connection requests.
        
        Args:
            campaign: Campaign to process
        
        Returns:
            List of connection requests created
        """
        try:
            await self.audit_agent.log_agent_action(
                agent_name="orchestrator",
                action="process_campaign",
                entity_id=str(campaign.id),
                metadata={"campaign_name": campaign.name}
            )
            
            # Discover profiles
            profiles_data = await self.discovery_agent.discover_profiles(
                company=campaign.company_name,
                designation=campaign.designation,
                limit=campaign.max_connections
            )
            
            connection_requests = []
            
            for profile_data in profiles_data:
                try:
                    connection_request = await self.process_profile(
                        campaign=campaign,
                        profile_data=profile_data
                    )
                    if connection_request:
                        connection_requests.append(connection_request)
                except Exception as e:
                    logger.error(f"Failed to process profile: {e}")
                    await self.audit_agent.log_exception(e, {"profile_data": profile_data})
                    continue
            
            await self.audit_agent.log_agent_action(
                agent_name="orchestrator",
                action="process_campaign_complete",
                entity_id=str(campaign.id),
                metadata={"requests_created": len(connection_requests)}
            )
            
            return connection_requests
        
        except Exception as e:
            logger.error(f"Campaign processing failed: {e}")
            await self.audit_agent.log_exception(e, {"campaign_id": str(campaign.id)})
            raise OrchestratorException(f"Failed to process campaign: {e}")
    
    async def process_profile(
        self,
        campaign: Campaign,
        profile_data: dict
    ) -> Optional[ConnectionRequest]:
        """
        Process a single profile through the agent pipeline.
        
        Args:
            campaign: Campaign context
            profile_data: Profile data from discovery
        
        Returns:
            ConnectionRequest if successful, None otherwise
        """
        try:
            linkedin_url = profile_data.get("linkedin_url")
            if not linkedin_url:
                return None
            
            # Check memory (duplicate check)
            is_duplicate, existing_profile = await self.memory_agent.check_duplicate(linkedin_url)
            if is_duplicate and existing_profile:
                logger.info(f"Skipping duplicate profile: {linkedin_url}")
                return None
            
            # Enrich profile
            enrichment_result = await self.enrichment_agent.enrich_profile(
                linkedin_url=linkedin_url,
                existing_profile=existing_profile
            )
            
            if not enrichment_result.success:
                logger.warning(f"Profile enrichment failed: {linkedin_url}")
                return None
            
            profile = enrichment_result.profile
            
            # Remember profile
            profile = await self.memory_agent.remember_profile(profile)
            
            # Generate note
            note = await self.note_agent.generate_note(
                profile=profile,
                campaign_context={
                    "company_name": campaign.company_name,
                    "designation": campaign.designation
                }
            )
            
            # Create connection request
            connection_request = ConnectionRequest(
                campaign_id=campaign.id,
                profile_id=profile.id,
                note_id=note.id,
                note=note,
                profile=profile
            )
            
            # Compliance check
            is_valid, error = await self.compliance_agent.validate_request(connection_request)
            if not is_valid:
                logger.warning(f"Connection request failed compliance: {error}")
                await self.audit_agent.log_operation(
                    operation="compliance_failed",
                    entity_type="connection_request",
                    entity_id=str(connection_request.id),
                    success=False,
                    error=error
                )
                return None
            
            # Send connection (or queue for approval)
            connection_request = await self.sender_agent.send_connection(connection_request)
            
            # Audit
            await self.audit_agent.log_operation(
                operation="connection_request_created",
                entity_type="connection_request",
                entity_id=str(connection_request.id),
                metadata={
                    "campaign_id": str(campaign.id),
                    "profile_id": str(profile.id),
                    "status": connection_request.status
                }
            )
            
            return connection_request
        
        except Exception as e:
            logger.error(f"Profile processing failed: {e}")
            await self.audit_agent.log_exception(e, {"profile_data": profile_data})
            return None
