"""LangGraph state machine for orchestrating agents."""
import logging
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from app.domain.campaign import Campaign
from app.domain.profile import Profile
from app.domain.connection_request import ConnectionRequest
from app.domain.note import Note

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State for the agent orchestration graph."""
    campaign: Campaign
    profile: Profile
    connection_request: ConnectionRequest
    note: Note
    step: str
    error: str | None


def create_state_machine():
    """Create the LangGraph state machine."""
    
    # Define nodes
    async def discovery_node(state: AgentState) -> AgentState:
        """Target discovery node."""
        logger.info("Executing discovery node")
        # Discovery logic will be injected
        state["step"] = "discovery_complete"
        return state
    
    async def enrichment_node(state: AgentState) -> AgentState:
        """Profile enrichment node."""
        logger.info("Executing enrichment node")
        state["step"] = "enrichment_complete"
        return state
    
    async def note_generation_node(state: AgentState) -> AgentState:
        """Note generation node."""
        logger.info("Executing note generation node")
        state["step"] = "note_generation_complete"
        return state
    
    async def compliance_node(state: AgentState) -> AgentState:
        """Compliance check node."""
        logger.info("Executing compliance node")
        state["step"] = "compliance_complete"
        return state
    
    async def memory_node(state: AgentState) -> AgentState:
        """Memory check node."""
        logger.info("Executing memory node")
        state["step"] = "memory_check_complete"
        return state
    
    async def sender_node(state: AgentState) -> AgentState:
        """Connection sender node."""
        logger.info("Executing sender node")
        state["step"] = "sender_complete"
        return state
    
    # Create graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("discovery", discovery_node)
    workflow.add_node("enrichment", enrichment_node)
    workflow.add_node("note_generation", note_generation_node)
    workflow.add_node("compliance", compliance_node)
    workflow.add_node("memory", memory_node)
    workflow.add_node("sender", sender_node)
    
    # Define edges
    workflow.set_entry_point("discovery")
    workflow.add_edge("discovery", "enrichment")
    workflow.add_edge("enrichment", "memory")
    workflow.add_edge("memory", "note_generation")
    workflow.add_edge("note_generation", "compliance")
    workflow.add_edge("compliance", "sender")
    workflow.add_edge("sender", END)
    
    # Compile graph
    app = workflow.compile()
    return app
