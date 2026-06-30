"""Agent-specific exceptions."""
from typing import Optional


class AgentException(Exception):
    """Base exception for agent errors."""
    pass


class DiscoveryAgentException(AgentException):
    """Exception raised by target discovery agent."""
    pass


class EnrichmentAgentException(AgentException):
    """Exception raised by profile enrichment agent."""
    pass


class NoteGenerationException(AgentException):
    """Exception raised by note generation agent."""
    pass


class ComplianceException(AgentException):
    """Exception raised by compliance/policy agent."""
    pass


class RateLimitException(AgentException):
    """Exception raised when rate limits are exceeded."""
    def __init__(self, message: str, retry_after: Optional[int] = None):
        super().__init__(message)
        self.retry_after = retry_after


class MemoryException(AgentException):
    """Exception raised by memory agent."""
    pass


class SenderException(AgentException):
    """Exception raised by connection sender agent."""
    pass


class OrchestratorException(AgentException):
    """Exception raised by orchestrator agent."""
    pass
