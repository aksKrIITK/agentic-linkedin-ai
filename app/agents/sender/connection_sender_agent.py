"""Connection sender agent."""
import logging
from datetime import datetime
from app.domain.connection_request import ConnectionRequest, ConnectionRequestStatus
from app.services.linkedin_service import get_linkedin_service
from app.exceptions.agent_exceptions import SenderException

logger = logging.getLogger(__name__)


class ConnectionSenderAgent:
    """Agent responsible for sending connection requests."""
    
    def __init__(self):
        """Initialize sender agent."""
        self.linkedin_service = get_linkedin_service()
    
    async def send_connection(
        self,
        connection_request: ConnectionRequest
    ) -> ConnectionRequest:
        """
        Send a connection request.
        
        Args:
            connection_request: Connection request to send
        
        Returns:
            Updated connection request
        """
        try:
            logger.info(f"Sending connection request: {connection_request.id}")
            
            # Get note content
            note_content = None
            if connection_request.note:
                note_content = connection_request.note.content
            
            # Send via LinkedIn service
            sent = await self.linkedin_service.send_connection_request(
                connection_request=connection_request,
                note_content=note_content
            )
            
            if sent:
                connection_request.status = ConnectionRequestStatus.SENT
                connection_request.sent_at = datetime.utcnow()
                logger.info(f"Connection request sent: {connection_request.id}")
            else:
                # Queued for human approval
                connection_request.status = ConnectionRequestStatus.PENDING
                logger.info(f"Connection request queued for approval: {connection_request.id}")
            
            return connection_request
        
        except Exception as e:
            logger.error(f"Failed to send connection request: {e}")
            connection_request.status = ConnectionRequestStatus.FAILED
            connection_request.error_message = str(e)
            raise SenderException(f"Failed to send connection: {e}")
    
    async def check_status(
        self,
        connection_request: ConnectionRequest
    ) -> ConnectionRequestStatus:
        """Check the status of a sent connection request."""
        try:
            status = await self.linkedin_service.check_connection_status(
                str(connection_request.id)
            )
            connection_request.status = status
            return status
        except Exception as e:
            logger.error(f"Failed to check connection status: {e}")
            return connection_request.status
