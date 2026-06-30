"""Audit agent for logging all operations."""
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from app.repositories.audit_repository import AuditRepository
from app.exceptions.agent_exceptions import AgentException

logger = logging.getLogger(__name__)


class AuditAgent:
    """Agent responsible for auditing and logging operations."""
    
    def __init__(self, audit_repository: AuditRepository):
        """Initialize audit agent."""
        self.audit_repository = audit_repository
    
    async def log_operation(
        self,
        operation: str,
        entity_type: str,
        entity_id: str,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        success: bool = True,
        error: Optional[str] = None
    ):
        """
        Log an operation to audit trail.
        
        Args:
            operation: Type of operation (e.g., "connection_sent", "profile_enriched")
            entity_type: Type of entity (e.g., "connection_request", "profile")
            entity_id: ID of the entity
            user_id: Optional user ID who performed the operation
            metadata: Optional additional metadata
            success: Whether operation was successful
            error: Optional error message
        """
        try:
            audit_entry = {
                "operation": operation,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "user_id": user_id,
                "metadata": metadata or {},
                "success": success,
                "error": error,
                "timestamp": datetime.utcnow()
            }
            
            await self.audit_repository.create(audit_entry)
            logger.info(f"Audit logged: {operation} on {entity_type}:{entity_id}")
        
        except Exception as e:
            logger.error(f"Failed to log audit entry: {e}")
            # Don't raise - audit failures shouldn't break operations
    
    async def log_agent_action(
        self,
        agent_name: str,
        action: str,
        entity_id: str,
        success: bool = True,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log an agent action."""
        await self.log_operation(
            operation=f"{agent_name}.{action}",
            entity_type="agent_action",
            entity_id=entity_id,
            metadata={
                "agent": agent_name,
                "action": action,
                **(metadata or {})
            },
            success=success,
            error=error
        )
    
    async def log_exception(
        self,
        exception: Exception,
        context: Optional[Dict[str, Any]] = None
    ):
        """Log an exception."""
        await self.log_operation(
            operation="exception",
            entity_type="system",
            entity_id="exception",
            metadata={
                "exception_type": type(exception).__name__,
                "exception_message": str(exception),
                **(context or {})
            },
            success=False,
            error=str(exception)
        )
