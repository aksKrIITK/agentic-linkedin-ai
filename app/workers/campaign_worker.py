"""Background worker for processing campaigns."""
import asyncio
import logging
from typing import Optional
from uuid import UUID
from app.domain.campaign import Campaign
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.profile_repository import ProfileRepository
from app.repositories.audit_repository import AuditRepository
from app.agents.orchestrator.orchestrator_agent import OrchestratorAgent
from app.services.scheduler_service import get_scheduler_service

logger = logging.getLogger(__name__)


class CampaignWorker:
    """Worker for processing campaigns asynchronously."""
    
    def __init__(
        self,
        campaign_repository: CampaignRepository,
        profile_repository: ProfileRepository,
        audit_repository: AuditRepository
    ):
        """Initialize campaign worker."""
        self.campaign_repository = campaign_repository
        self.orchestrator = OrchestratorAgent(profile_repository, audit_repository)
    
    async def process_campaign(self, campaign_id: UUID):
        """Process a campaign asynchronously."""
        try:
            logger.info(f"Starting campaign processing: {campaign_id}")
            
            campaign = await self.campaign_repository.get_by_id(campaign_id)
            if not campaign:
                logger.error(f"Campaign not found: {campaign_id}")
                return
            
            # Process campaign through orchestrator
            connection_requests = await self.orchestrator.process_campaign(campaign)
            
            logger.info(
                f"Campaign processing complete: {campaign_id}, "
                f"created {len(connection_requests)} connection requests"
            )
        
        except Exception as e:
            logger.error(f"Campaign processing failed: {e}")
            raise
    
    async def process_campaign_async(self, campaign_id: UUID):
        """Process campaign in background."""
        asyncio.create_task(self.process_campaign(campaign_id))


# Celery task example (if using Celery)
# from celery import Celery
# 
# celery_app = Celery('campaign_worker')
# 
# @celery_app.task
# def process_campaign_task(campaign_id: str):
#     """Celery task for processing campaign."""
#     # Implementation
#     pass
