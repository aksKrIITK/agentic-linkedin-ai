"""Agent management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.connection_request import ConnectionRequest
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.profile_repository import ProfileRepository
from app.repositories.audit_repository import AuditRepository
from app.agents.orchestrator.orchestrator_agent import OrchestratorAgent

router = APIRouter(prefix="/agents", tags=["agents"])


# Dependency for database session (placeholder)
async def get_db() -> AsyncSession:
    """Get database session."""
    return None


async def get_orchestrator(
    db: AsyncSession = Depends(get_db)
) -> OrchestratorAgent:
    """Get orchestrator agent."""
    profile_repo = ProfileRepository(db)
    audit_repo = AuditRepository(db)
    return OrchestratorAgent(profile_repo, audit_repo)


@router.post("/process/{campaign_id}", response_model=List[ConnectionRequest])
async def process_campaign(
    campaign_id: UUID,
    orchestrator: OrchestratorAgent = Depends(get_orchestrator),
    campaign_repo: CampaignRepository = Depends(lambda: CampaignRepository(None))
):
    """Process a campaign through the agent system."""
    try:
        campaign = await campaign_repo.get_by_id(campaign_id)
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        
        connection_requests = await orchestrator.process_campaign(campaign)
        return connection_requests
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process campaign: {str(e)}"
        )


@router.get("/status/{campaign_id}")
async def get_agent_status(
    campaign_id: UUID
):
    """Get agent processing status for a campaign."""
    # This would return current status of agent processing
    return {
        "campaign_id": str(campaign_id),
        "status": "processing",
        "progress": 0
    }
