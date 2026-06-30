"""Campaign domain model."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class CampaignStatus(str, Enum):
    """Campaign status enumeration."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class Campaign(BaseModel):
    """Campaign domain model."""
    id: UUID = Field(default_factory=uuid4)
    name: str
    company_name: str
    designation: str
    status: CampaignStatus = CampaignStatus.DRAFT
    max_connections: int = Field(default=100, ge=1, le=1000)
    notes_per_day: int = Field(default=20, ge=1, le=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_by: Optional[str] = None
    
    class Config:
        use_enum_values = True


class CampaignCreate(BaseModel):
    """Campaign creation DTO."""
    name: str
    company_name: str
    designation: str
    max_connections: int = 100
    notes_per_day: int = 20


class CampaignUpdate(BaseModel):
    """Campaign update DTO."""
    name: Optional[str] = None
    status: Optional[CampaignStatus] = None
    max_connections: Optional[int] = None
    notes_per_day: Optional[int] = None
