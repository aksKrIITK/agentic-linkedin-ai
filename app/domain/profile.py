"""Profile domain model."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class Profile(BaseModel):
    """LinkedIn profile domain model."""
    id: UUID = Field(default_factory=uuid4)
    linkedin_url: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    headline: Optional[str] = None
    company: Optional[str] = None
    designation: Optional[str] = None
    location: Optional[str] = None
    profile_image_url: Optional[str] = None
    enriched_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        from_attributes = True


class ProfileEnrichmentResult(BaseModel):
    """Result of profile enrichment."""
    profile: Profile
    success: bool
    error: Optional[str] = None
