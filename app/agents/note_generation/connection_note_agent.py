"""Connection note generation agent."""
import logging
from typing import Optional
from app.domain.note import Note, NoteGenerateRequest
from app.domain.profile import Profile
from app.services.llm_service import get_llm_service
from app.utils.text_sanitizer import sanitize_note_content
from app.exceptions.agent_exceptions import NoteGenerationException

logger = logging.getLogger(__name__)


class ConnectionNoteAgent:
    """Agent responsible for generating personalized connection notes."""
    
    def __init__(self):
        """Initialize note generation agent."""
        self.llm_service = get_llm_service()
    
    async def generate_note(
        self,
        profile: Profile,
        campaign_context: Optional[dict] = None
    ) -> Note:
        """
        Generate a personalized connection note.
        
        Args:
            profile: Target profile
            campaign_context: Optional campaign context (company, designation, etc.)
        
        Returns:
            Generated Note
        """
        try:
            logger.info(f"Generating note for profile: {profile.linkedin_url}")
            
            # Load prompt template
            prompt = await self._load_prompt_template()
            
            # Build context
            context = self._build_context(profile, campaign_context)
            
            # Generate note using LLM
            system_prompt = """You are a professional networking assistant. 
            Generate personalized, authentic connection request notes for LinkedIn.
            Keep notes concise (under 300 characters), professional, and genuine.
            Avoid generic templates. Reference specific details from the profile."""
            
            user_prompt = prompt.format(**context)
            
            note_content = await self.llm_service.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.8,
                max_tokens=200
            )
            
            # Sanitize and validate
            note_content = sanitize_note_content(note_content)
            
            if len(note_content) < 10:
                raise NoteGenerationException("Generated note is too short")
            
            if len(note_content) > 300:
                note_content = note_content[:297] + "..."
            
            note = Note(
                profile_id=profile.id,
                content=note_content,
                generated_by="note_generation_agent"
            )
            
            logger.info(f"Generated note: {note_content[:50]}...")
            return note
        
        except Exception as e:
            logger.error(f"Note generation failed: {e}")
            raise NoteGenerationException(f"Failed to generate note: {e}")
    
    def _build_context(
        self,
        profile: Profile,
        campaign_context: Optional[dict]
    ) -> dict:
        """Build context dictionary for prompt."""
        context = {
            "first_name": profile.first_name or "there",
            "full_name": profile.full_name or "Professional",
            "headline": profile.headline or "professional",
            "company": profile.company or "your company",
            "designation": profile.designation or "professional",
        }
        
        if campaign_context:
            context.update({
                "campaign_company": campaign_context.get("company_name", ""),
                "campaign_designation": campaign_context.get("designation", ""),
            })
        
        return context
    
    async def _load_prompt_template(self) -> str:
        """Load prompt template from file."""
        try:
            from pathlib import Path
            prompt_path = Path(__file__).parent.parent.parent / "prompts" / "connection_note.prompt"
            if prompt_path.exists():
                return prompt_path.read_text()
            else:
                # Default template
                return """Generate a personalized LinkedIn connection request note for:
                
First Name: {first_name}
Full Name: {full_name}
Headline: {headline}
Company: {company}
Designation: {designation}

Campaign Context:
Company: {campaign_company}
Target Designation: {campaign_designation}

Write a brief, authentic note (under 300 characters) that:
- Addresses them by first name
- References something specific from their profile
- Explains why you'd like to connect
- Is professional and genuine"""
        except Exception as e:
            logger.warning(f"Failed to load prompt template: {e}")
            return "Generate a personalized LinkedIn connection note for {first_name}."
