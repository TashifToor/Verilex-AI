"""Supervisor Agent - Orchestrates task routing and intent detection."""

import logging
from typing import Optional, Dict, Any
from agents.state import AgentState

logger = logging.getLogger(__name__)


class SupervisorAgent:
    """
    Supervisor Agent responsible for:
    - Intent detection from user input
    - Task routing to specialized agents
    - Orchestration of the analysis workflow
    """

    ANALYSIS_TYPES = {
        "contract": ["analyze contract", "contract analysis", "review contract", "contract risk"],
        "scam": ["detect scam", "scam detection", "phishing", "suspicious", "fake"],
        "business": ["verify business", "business verification", "company check", "trust score"],
        "document": ["document analysis", "extract information", "document intelligence", "summarize"],
        "legal": ["legal question", "explain legal", "legal advice", "rights", "responsibilities"],
    }

    @staticmethod
    def detect_intent(user_query: str, document_type: Optional[str] = None) -> str:
        """
        Detect user intent from query and document type.
        
        Args:
            user_query: User's input query
            document_type: Type of document being analyzed
            
        Returns:
            Detected analysis type (contract, scam, business, document, legal)
        """
        if not user_query:
            return document_type or "document"

        query_lower = user_query.lower()

        # Check for explicit intent keywords
        for analysis_type, keywords in SupervisorAgent.ANALYSIS_TYPES.items():
            for keyword in keywords:
                if keyword in query_lower:
                    return analysis_type

        # Fallback to document type if provided
        if document_type:
            return document_type

        # Default to document analysis
        return "document"

    @staticmethod
    def should_route_to_agent(analysis_type: str, agent_name: str) -> bool:
        """
        Determine if a specific agent should be invoked.
        
        Args:
            analysis_type: Type of analysis
            agent_name: Name of the agent
            
        Returns:
            True if agent should be invoked
        """
        # Routing logic
        routing_map = {
            "contract": ["contract_agent", "document_agent", "legal_agent", "risk_agent"],
            "scam": ["scam_agent", "document_agent", "risk_agent"],
            "business": ["business_agent", "risk_agent"],
            "document": ["document_agent", "legal_agent", "risk_agent"],
            "legal": ["legal_agent", "document_agent"],
        }

        return agent_name in routing_map.get(analysis_type, [])

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process state through Supervisor agent.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state
        """
        try:
            state.add_log("Supervisor: Starting intent detection and routing")

            # Detect intent
            state.intent = SupervisorAgent.detect_intent(
                state.user_query,
                state.analysis_type
            )
            state.add_log(f"Supervisor: Detected intent - {state.intent}")

            # Determine which agents to invoke
            agents_to_invoke = []
            for agent in ["contract_agent", "scam_agent", "business_agent", "document_agent", "legal_agent", "risk_agent"]:
                if SupervisorAgent.should_route_to_agent(state.intent, agent):
                    agents_to_invoke.append(agent)

            state.add_log(f"Supervisor: Routing to agents - {', '.join(agents_to_invoke)}")

            return state

        except Exception as e:
            logger.error(f"Supervisor agent error: {str(e)}")
            state.add_error(f"Supervisor error: {str(e)}")
            return state
