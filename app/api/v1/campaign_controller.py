"""Campaign management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.campaign import Campaign, CampaignCreate, CampaignUpdate
from app.repositories.campaign_repository import CampaignRepository
from app.services.scheduler_service import get_scheduler_service

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


# Dependency for database session (placeholder)
async def get_db() -> AsyncSession:
    """Get database session."""
    # In production, this would get from dependency injection
    # For now, return None as placeholder
    return None


async def get_campaign_repository(
    db: AsyncSession = Depends(get_db)
) -> CampaignRepository:
    """Get campaign repository."""
    return CampaignRepository(db)


@router.post("", response_model=Campaign, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    campaign_data: CampaignCreate,
    repository: CampaignRepository = Depends(get_campaign_repository)
):
    """Create a new campaign."""
    try:
        campaign = Campaign(**campaign_data.model_dump())
        campaign = await repository.create(campaign)
        return campaign
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create campaign: {str(e)}"
        )


@router.get("", response_model=List[Campaign])
async def list_campaigns(
    skip: int = 0,
    limit: int = 100,
    repository: CampaignRepository = Depends(get_campaign_repository)
):
    """List all campaigns."""
    try:
        campaigns = await repository.get_all(skip=skip, limit=limit)
        return campaigns
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list campaigns: {str(e)}"
        )


@router.get("/{campaign_id}", response_model=Campaign)
async def get_campaign(
    campaign_id: UUID,
    repository: CampaignRepository = Depends(get_campaign_repository)
):
    """Get a campaign by ID."""
    try:
        campaign = await repository.get_by_id(campaign_id)
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        return campaign
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get campaign: {str(e)}"
        )


@router.patch("/{campaign_id}", response_model=Campaign)
async def update_campaign(
    campaign_id: UUID,
    campaign_update: CampaignUpdate,
    repository: CampaignRepository = Depends(get_campaign_repository)
):
    """Update a campaign."""
    try:
        campaign = await repository.get_by_id(campaign_id)
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        
        update_data = campaign_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(campaign, field, value)
        
        campaign = await repository.update(campaign)
        return campaign
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update campaign: {str(e)}"
        )


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_campaign(
    campaign_id: UUID,
    repository: CampaignRepository = Depends(get_campaign_repository)
):
    """Delete a campaign."""
    try:
        success = await repository.delete(campaign_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete campaign: {str(e)}"
        )


@router.post("/{campaign_id}/start", response_model=Campaign)
async def start_campaign(
    campaign_id: UUID,
    repository: CampaignRepository = Depends(get_campaign_repository)
):
    """Start a campaign."""
    try:
        campaign = await repository.get_by_id(campaign_id)
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Campaign not found"
            )
        
        from app.domain.campaign import CampaignStatus
        from datetime import datetime
        
        campaign.status = CampaignStatus.ACTIVE
        campaign.started_at = datetime.utcnow()
        campaign = await repository.update(campaign)
        
        # Trigger campaign processing (would use worker in production)
        # await process_campaign_async(campaign)
        
        return campaign
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start campaign: {str(e)}"
        )
