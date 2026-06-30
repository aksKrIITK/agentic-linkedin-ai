"""Utilities for extracting names from text."""
import re
from typing import Optional, Tuple


def extract_first_name(full_name: str) -> Optional[str]:
    """Extract first name from full name."""
    if not full_name:
        return None
    
    # Remove extra whitespace
    name = " ".join(full_name.split())
    
    # Split by common separators
    parts = re.split(r'[,\s]+', name)
    
    if parts:
        first_name = parts[0].strip()
        # Remove titles
        first_name = re.sub(r'^(Mr|Mrs|Ms|Dr|Prof)\.?\s*', '', first_name, flags=re.IGNORECASE)
        return first_name if first_name else None
    
    return None


def extract_full_name(text: str) -> Optional[str]:
    """Extract full name from text."""
    if not text:
        return None
    
    # Common patterns for names
    patterns = [
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',  # Capitalized words
        r'([A-Z][a-z]+\s+[A-Z]\.?\s+[A-Z][a-z]+)',  # First M. Last
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()
    
    return None


def parse_name(full_name: str) -> Tuple[Optional[str], Optional[str]]:
    """Parse full name into first and last name."""
    if not full_name:
        return None, None
    
    name = " ".join(full_name.split())
    parts = name.split()
    
    if len(parts) == 1:
        return parts[0], None
    elif len(parts) >= 2:
        return parts[0], parts[-1]
    
    return None, None
