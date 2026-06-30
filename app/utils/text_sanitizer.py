"""Text sanitization utilities."""
import re
from typing import Optional


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """Sanitize text by removing unwanted characters and normalizing."""
    if not text:
        return ""
    
    # Remove control characters except newlines and tabs
    text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Trim
    text = text.strip()
    
    # Apply max length if specified
    if max_length and len(text) > max_length:
        text = text[:max_length].rsplit(' ', 1)[0]  # Cut at word boundary
    
    return text


def sanitize_linkedin_url(url: str) -> Optional[str]:
    """Sanitize and validate LinkedIn URL."""
    if not url:
        return None
    
    url = url.strip()
    
    # Remove query parameters and fragments
    url = url.split('?')[0].split('#')[0]
    
    # Validate LinkedIn URL pattern
    linkedin_pattern = r'^https?://(www\.)?linkedin\.com/in/[\w-]+/?$'
    if not re.match(linkedin_pattern, url):
        return None
    
    return url


def sanitize_note_content(content: str) -> str:
    """Sanitize connection note content."""
    # Remove HTML tags
    content = re.sub(r'<[^>]+>', '', content)
    
    # Remove URLs (to prevent spam)
    content = re.sub(r'https?://\S+', '', content)
    
    # Sanitize and limit length
    content = sanitize_text(content, max_length=300)
    
    return content
