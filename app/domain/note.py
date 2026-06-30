"""Note domain model."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class Note(BaseModel):
    """Connection note domain model."""
    id: UUID = Field(default_factory=uuid4)
    profile_id: UUID
    content: str = Field(..., min_length=10, max_length=300)
    generated_by: str = "note_generation_agent"
    approved: bool = False
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        from_attributes = True


class NoteGenerateRequest(BaseModel):
    """Request to generate a note."""
    profile_id: UUID
    campaign_context: Optional[dict] = None
