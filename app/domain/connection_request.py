"""Connection request domain model."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from app.domain.profile import Profile
from app.domain.note import Note


class ConnectionRequestStatus(str, Enum):
    """Connection request status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SENT = "sent"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    FAILED = "failed"


class ConnectionRequest(BaseModel):
    """Connection request domain model."""
    id: UUID = Field(default_factory=uuid4)
    campaign_id: UUID
    profile_id: UUID
    profile: Optional[Profile] = None
    note: Optional[Note] = None
    note_id: Optional[UUID] = None
    status: ConnectionRequestStatus = ConnectionRequestStatus.PENDING
    requires_approval: bool = True
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True


class ConnectionRequestCreate(BaseModel):
    """Connection request creation DTO."""
    campaign_id: UUID
    profile_id: UUID
    note_id: Optional[UUID] = None
